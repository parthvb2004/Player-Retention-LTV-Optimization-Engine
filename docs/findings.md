# Phase 2: SQL & Exploratory Data Analysis Findings

## Key Insights
- **Funnel Drop-off:** The steepest drop occurs immediately between install and Day 1 (50,000 installs → 17,503 active on D1, a 65.0% drop), tapering to 8,407 on D7 and 3,145 on D30, with 1,470 total payers (2.94% of installs).
- **Channel Quality vs. Monetization:** `organic` leads on both retention (D1: 0.381, D7: 0.199, D30: 0.083) and monetization (ARPU: $0.427, payer rate: 3.19%), followed closely by `paid_social` on ARPU ($0.417; D1: 0.348, D7: 0.168, D30: 0.061), while `ads_network` lags on both retention (D1: 0.322, D7: 0.138, D30: 0.045) and ARPU ($0.250; payer rate: 2.67%).
- **30-Day LTV Trajectory:** Cumulative revenue per install is still rising steadily at Day 30 rather than flatlining (~$0.31 for `organic`, ~$0.29 for `paid_social`, and ~$0.19 for `ads_network`), meaning LTV models need a longer post-install horizon or tail modeling rather than cutting off prematurely.
- **Revenue Concentration (Whale Effect):** The top payer decile (decile 1) generates 54.0% ($9,976) of payer revenue—and the top three deciles combined drive 79.4%—so retention offers should prioritize high-value players at risk of churning instead of blanket incentives.

## Phase 3: Survival Analysis & A/B Test Findings

What to write in docs/findings.md
1. Organic players survive longest (day-30 survival 11.2% vs 8.3% paid_social vs 5.9% ads_network); log-rank p < 1e-95.
2. Hazard ratios vs ads_network: organic 0.78, paid_social 0.90. Country and device show no significant effect on lifetime.
3. New onboarding (B) cuts the churn hazard by about 3.5% (HR 0.965, CI 0.948 to 0.983); this matches the planted effect.
4. Pre-specified D7 test: +0.61 pts, CI -0.05 to +1.26, p = 0.070, inconclusive. D1 and D30 are directionally positive but don't survive multiple-testing correction.
5. ARPU difference (+$0.061) has a CI spanning zero, so inconclusive.
6. The test's MDE is 0.94 pts; it was underpowered for the true effect, which would need about 60k players per arm to detect.
7. Recommendation: the flow plausibly helps. Run a larger test with survival as the primary analysis, or ship it as a low-risk change if there's no harm on guardrail metrics.
