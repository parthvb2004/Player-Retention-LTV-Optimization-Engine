import numpy as np
import pandas as pd
from pathlib import Path

CONFIG = {
    "seed": 42,
    "n_players": 50_000,
    "start_date": "2026-01-01",
    "install_window_days": 90,
    "obs_days_total": 120,
    # channel: (share of players, log-scale quality shift)
    "channels": {
        "organic": (0.30, 0.35),
        "paid_social": (0.40, 0.00),
        "ads_network": (0.30, -0.30),
    },
    "countries": {"IN": 0.35, "US": 0.20, "BR": 0.15, "ID": 0.15, "GB": 0.15},
    "country_pay_effect": {"IN": -0.6, "US": 0.7, "BR": -0.2, "ID": -0.4, "GB": 0.5},
    "devices": {"android": 0.70, "ios": 0.30},
    "ios_pay_effect": 0.5,
    # lifetime ~ Weibull(shape) * scale; shape < 1 means early churn dominates
    "base_lifetime_scale": 2.5,
    "weibull_shape": 0.40,
    "engagement_sd_on_log_scale": 0.6,
    "ab_lifetime_multiplier": 1.12,
    # payments
    "pay_base_logit": -2.8,
    "purchase_prob_per_active_day": 0.10,
    "whale_share_of_payers": 0.10,
    "whale_multiplier": 8.0,
    "median_purchase_usd": 2.0,
}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def generate(config=CONFIG):
    rng = np.random.default_rng(config["seed"])
    n = config["n_players"]
    start = pd.Timestamp(config["start_date"])
    obs_end = start + pd.Timedelta(days=config["obs_days_total"])

    # ---------- observable player attributes ----------
    ch_names = list(config["channels"])
    channel = rng.choice(ch_names, size=n, p=[config["channels"][c][0] for c in ch_names])
    quality = np.array([config["channels"][c][1] for c in channel])
    country = rng.choice(list(config["countries"]), size=n, p=list(config["countries"].values()))
    device = rng.choice(list(config["devices"]), size=n, p=list(config["devices"].values()))
    ab_group = rng.choice(["A", "B"], size=n)
    install_offset = rng.integers(0, config["install_window_days"], size=n)
    install_date = start + pd.to_timedelta(install_offset, unit="D")
    obs_days = np.asarray((obs_end - install_date).days)  # days observable per player

    # ---------- hidden traits ----------
    z = rng.normal(size=n)  # engagement
    offer_sensitivity = rng.beta(2, 5, size=n)  # used in Phase 5

    scale = np.exp(
        np.log(config["base_lifetime_scale"])
        + config["engagement_sd_on_log_scale"] * z
        + quality
    )
    scale = scale * np.where(ab_group == "B", config["ab_lifetime_multiplier"], 1.0)
    lifetime = scale * rng.weibull(config["weibull_shape"], size=n)
    churn_day = np.floor(lifetime).astype(np.int64)  # last day the player can be active
    play_prob = sigmoid(0.8 + 0.8 * z)  # chance of playing on an active day

    country_eff = np.array([config["country_pay_effect"][c] for c in country])
    ios_eff = np.where(device == "ios", config["ios_pay_effect"], 0.0)
    pay_logit = config["pay_base_logit"] + 0.8 * z + country_eff + ios_eff
    is_payer_type = rng.random(n) < sigmoid(pay_logit)
    is_whale = is_payer_type & (rng.random(n) < config["whale_share_of_payers"])
    log_spend = np.log(config["median_purchase_usd"]) + np.where(
        is_whale, np.log(config["whale_multiplier"]), 0.0
    )

    # ---------- sessions and purchases ----------
    s_pid, s_day, s_len, s_lvl = [], [], [], []
    p_pid, p_day, p_amt = [], [], []

    for i in range(n):
        last_day = min(churn_day[i], obs_days[i] - 1)
        days = np.arange(0, last_day + 1)
        if len(days) > 1:
            plays = rng.random(len(days)) < play_prob[i]
            plays[0] = True  # install day always has a session
            days = days[plays]

        reps = 1 + rng.poisson(0.4 * np.exp(0.3 * z[i]), size=len(days))
        d = np.repeat(days, reps)
        m = len(d)
        s_pid.append(np.full(m, i + 1))
        s_day.append(d)
        s_len.append(np.round(rng.lognormal(np.log(6) + 0.25 * z[i], 0.5, size=m), 1))
        s_lvl.append(rng.poisson(1.5 * np.exp(0.3 * z[i]), size=m))

        if is_payer_type[i]:
            buy = rng.random(len(days)) < config["purchase_prob_per_active_day"]
            if buy.any():
                pd_days = days[buy]
                p_pid.append(np.full(len(pd_days), i + 1))
                p_day.append(pd_days)
                p_amt.append(np.round(rng.lognormal(log_spend[i], 0.8, size=len(pd_days)), 2))

    pid_all = np.arange(1, n + 1)
    install_np = install_date.values

    players = pd.DataFrame({
        "player_id": pid_all,
        "install_date": install_date,
        "channel": channel,
        "country": country,
        "device": device,
        "ab_group": ab_group,
    })

    s_pid = np.concatenate(s_pid)
    s_day = np.concatenate(s_day)
    sessions = pd.DataFrame({
        "player_id": s_pid,
        "session_date": install_np[s_pid - 1] + s_day.astype("timedelta64[D]"),
        "day_since_install": s_day,
        "session_length_min": np.concatenate(s_len),
        "levels_completed": np.concatenate(s_lvl),
    })

    if p_pid:
        p_pid = np.concatenate(p_pid)
        p_day = np.concatenate(p_day)
        purchases = pd.DataFrame({
            "player_id": p_pid,
            "purchase_date": install_np[p_pid - 1] + p_day.astype("timedelta64[D]"),
            "amount": np.concatenate(p_amt),
        })
    else:
        purchases = pd.DataFrame(columns=["player_id", "purchase_date", "amount"])

    truth = pd.DataFrame({
        "player_id": pid_all,
        "engagement_z": z,
        "lifetime_days": lifetime,
        "play_prob": play_prob,
        "is_payer_type": is_payer_type,
        "is_whale": is_whale,
        "offer_sensitivity": offer_sensitivity,
    })
    return players, sessions, purchases, truth


if __name__ == "__main__":
    out = Path("data/raw")
    out.mkdir(parents=True, exist_ok=True)
    players, sessions, purchases, truth = generate()
    players.to_csv(out / "players.csv", index=False)
    sessions.to_csv(out / "sessions.csv", index=False)
    purchases.to_csv(out / "purchases.csv", index=False)
    truth.to_csv(out / "truth.csv", index=False)
    print(f"players={len(players):,} sessions={len(sessions):,} purchases={len(purchases):,}")