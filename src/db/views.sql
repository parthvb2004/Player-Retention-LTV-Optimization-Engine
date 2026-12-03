-- Revenue per player (zero for non-payers)
CREATE OR REPLACE VIEW player_revenue AS
SELECT p.player_id,
       COALESCE(SUM(pu.amount), 0) AS revenue,
       COUNT(pu.amount)            AS n_purchases
FROM players p
LEFT JOIN purchases pu USING (player_id)
GROUP BY p.player_id;

-- Activity summary per player
CREATE OR REPLACE VIEW player_activity AS
SELECT player_id,
       COUNT(DISTINCT day_since_install) AS active_days,
       MAX(day_since_install)            AS last_active_day,
       SUM(session_length_min)           AS total_minutes
FROM sessions
GROUP BY player_id;

-- Classic retention flags: did the player play exactly on day N?
CREATE OR REPLACE VIEW retention_flags AS
SELECT p.player_id, p.channel, p.country, p.device, p.ab_group, p.install_date,
       MAX(CASE WHEN s.day_since_install = 1  THEN 1 ELSE 0 END) AS d1,
       MAX(CASE WHEN s.day_since_install = 7  THEN 1 ELSE 0 END) AS d7,
       MAX(CASE WHEN s.day_since_install = 30 THEN 1 ELSE 0 END) AS d30
FROM players p
LEFT JOIN sessions s USING (player_id)
GROUP BY p.player_id, p.channel, p.country, p.device, p.ab_group, p.install_date;