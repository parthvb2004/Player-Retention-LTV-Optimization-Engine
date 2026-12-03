# Simulation & Business Assumptions

## Core Simulation Parameters
| Area | Choice | Why / Notes |
| :--- | :--- | :--- |
| Players | 50,000, installed over days 0–89 (90-day window) | Large enough for stable cohorts, A/B power, and ML training while fast to simulate |
| Observation Window | 120 days from start | Every player installed by day 89 has at least 31 days of observation, so D30 is measurable for all |
| Channels & CAC | organic 30% (best quality, CAC ~.50), paid_social 40% (mid quality, CAC ~.50), ds_network 30% (lowest quality, CAC ~.80) | Paid traffic usually retains worse than organic; explicit CAC lets LTV vs. CAC ROI be evaluated |
| Retention Targets | ~35% D1, ~15% D7, ~5% D30 (overall baseline) | Typical casual free-to-play mobile game retention curve |
| Payer Conversion | ~3% of players make at least one purchase | Typical F2P conversion rate |
| Spending Distribution | Right-skewed (lognormal/pareto-like), with ~10% of payers acting as "whales" (~8x median/base payer spend) | Real F2P revenue is heavily concentrated among a small fraction of spenders |
| A/B Test (onboarding_v2) | 50% treatment (onboarding_v2), 50% control (control); treatment increases effective lifetime/retention by ~12% | Gives Phase 3 a realistic experiment to analyze with statistical tests |
| Offer Sensitivity | Hidden per-player trait (offer_sensitivity in [0, 1]) | Used in Phase 5 so decision policies can learn who responds to retention offers |

## Key Design & Anti-Leakage Rules
- **Latent Engagement (z)**: Each player has a hidden engagement score z that drives baseline lifetime, session frequency, session length, and purchase propensity—creating genuine early-behavior signal for churn/LTV models.
- **Truth vs. Observed Data**: Hidden attributes (z, 	rue_lifetime_days, offer_sensitivity, b_group if treated as latent/unobserved in raw logs) are saved to a separate ground-truth file in data/ (e.g., data/truth_players.parquet or .csv).
- **Strict Anti-Leakage**: src/models/ must **never** read the ground-truth file as features. Ground truth is strictly for model evaluation/validation and Phase 5 policy simulation.
