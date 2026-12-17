import numpy as np
import pandas as pd

FEATURE_DAYS = 3                 # behavior window: days 0..3 after install
LABEL_START, LABEL_END = 8, 30   # churn label window
HORIZON_END = 30                 # LTV target window ends here

CAT_COLS = ["channel", "country", "device"]
COUNT_COLS = ["n_sessions", "active_days", "total_minutes", "avg_session_min",
              "max_session_min", "total_levels", "d0_minutes", "d0_levels",
              "n_purchases_early", "spend_early"]
FLAG_COLS = ["played_d1", "played_d2", "played_d3"]

FEATURE_SQL = f"""
WITH early AS (
  SELECT player_id,
         COUNT(*)                          AS n_sessions,
         COUNT(DISTINCT day_since_install) AS active_days,
         SUM(session_length_min)           AS total_minutes,
         AVG(session_length_min)           AS avg_session_min,
         MAX(session_length_min)           AS max_session_min,
         SUM(levels_completed)             AS total_levels,
         SUM(CASE WHEN day_since_install = 0 THEN session_length_min ELSE 0 END) AS d0_minutes,
         SUM(CASE WHEN day_since_install = 0 THEN levels_completed ELSE 0 END)   AS d0_levels,
         MAX(CASE WHEN day_since_install = 1 THEN 1 ELSE 0 END) AS played_d1,
         MAX(CASE WHEN day_since_install = 2 THEN 1 ELSE 0 END) AS played_d2,
         MAX(CASE WHEN day_since_install = 3 THEN 1 ELSE 0 END) AS played_d3
  FROM sessions
  WHERE day_since_install <= {FEATURE_DAYS}
  GROUP BY player_id
),
early_pay AS (
  SELECT pu.player_id, COUNT(*) AS n_purchases_early, SUM(pu.amount) AS spend_early
  FROM purchases pu JOIN players p USING (player_id)
  WHERE date_diff('day', p.install_date, pu.purchase_date) <= {FEATURE_DAYS}
  GROUP BY pu.player_id
),
label AS (
  SELECT player_id,
         MAX(CASE WHEN day_since_install BETWEEN {LABEL_START} AND {LABEL_END} THEN 1 ELSE 0 END) AS retained
  FROM sessions
  GROUP BY player_id
),
future_pay AS (
  SELECT pu.player_id, SUM(pu.amount) AS future_revenue
  FROM purchases pu JOIN players p USING (player_id)
  WHERE date_diff('day', p.install_date, pu.purchase_date) BETWEEN {FEATURE_DAYS + 1} AND {HORIZON_END}
  GROUP BY pu.player_id
)
SELECT p.player_id, p.install_date, p.channel, p.country, p.device,
       e.n_sessions, e.active_days, e.total_minutes, e.avg_session_min, e.max_session_min,
       e.total_levels, e.d0_minutes, e.d0_levels, e.played_d1, e.played_d2, e.played_d3,
       COALESCE(ep.n_purchases_early, 0) AS n_purchases_early,
       COALESCE(ep.spend_early, 0)       AS spend_early,
       COALESCE(l.retained, 0)           AS retained,
       COALESCE(fp.future_revenue, 0)    AS future_revenue
FROM players p
JOIN early e USING (player_id)
LEFT JOIN early_pay ep USING (player_id)
LEFT JOIN label l USING (player_id)
LEFT JOIN future_pay fp USING (player_id)
ORDER BY p.player_id
"""


def load_features(con):
    df = con.execute(FEATURE_SQL).df()
    df["churn"] = 1 - df["retained"]
    return df


def make_X(df):
    """Model matrix: log-transform skewed counts, one-hot the categories."""
    X = df[CAT_COLS + COUNT_COLS + FLAG_COLS].copy()
    X[COUNT_COLS] = np.log1p(X[COUNT_COLS])
    return pd.get_dummies(X, columns=CAT_COLS, dtype=float)