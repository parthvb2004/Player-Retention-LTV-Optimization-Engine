import pandas as pd

players = pd.read_csv("data/raw/players.csv")
sessions = pd.read_csv("data/raw/sessions.csv")
purchases = pd.read_csv("data/raw/purchases.csv")

n = len(players)
active = sessions[["player_id", "day_since_install"]].drop_duplicates()

print("--- Retention (played exactly on day N) ---")
for day in (1, 7, 30):
    r = active.loc[active.day_since_install == day, "player_id"].nunique() / n
    print(f"D{day}: {r:.1%}")

payers = purchases.player_id.nunique()
print("\n--- Monetization ---")
print(f"Payer conversion: {payers / n:.2%}")
print(f"ARPU:  ${purchases.amount.sum() / n:.3f}")
print(f"ARPPU: ${purchases.amount.sum() / payers:.2f}")
top = purchases.groupby("player_id").amount.sum().sort_values(ascending=False)
print(f"Top 10% of payers' share of revenue: {top.head(max(1, len(top)//10)).sum() / top.sum():.0%}")

print("\n--- D7 retention by channel ---")
d7 = active[active.day_since_install == 7].player_id
players["d7"] = players.player_id.isin(d7)
print(players.groupby("channel").d7.mean().round(3))