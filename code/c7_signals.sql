%%sql
-- STEP 7 - Signals: one small GROUP BY table per data source

-- Logins (real data): how many countries, any login from a known attacker IP, confirmed takeovers
CREATE OR REPLACE TABLE sig_logins AS
SELECT account_id,
       COUNT(*) AS logins,
       COUNT(DISTINCT country) AS countries,
       MAX(CASE WHEN is_attack_ip = true AND login_successful = true THEN 1 ELSE 0 END) AS attack_ip_login,
       MAX(CASE WHEN is_account_takeover = true THEN 1 ELSE 0 END) AS confirmed_takeover
FROM logins
GROUP BY account_id;

-- Sharing: days on which one account logged in from 2 or more countries
CREATE OR REPLACE TABLE sig_sharing AS
SELECT t.account_id, COUNT(*) AS shared_days
FROM (SELECT account_id, DATE(login_timestamp) AS login_day
      FROM logins
      WHERE login_successful = true
      GROUP BY account_id, DATE(login_timestamp)
      HAVING COUNT(DISTINCT country) >= 2) t
GROUP BY t.account_id;

-- Usage: volume, blocked requests, bot-like timing, days at the plan limit
CREATE OR REPLACE TABLE sig_usage AS
SELECT u.account_id,
       COUNT(*) AS active_days,
       SUM(u.requests) AS requests,
       SUM(u.blocked_requests) AS blocked_requests,
       AVG(u.timing_regularity) AS timing_regularity,
       AVG(u.night_share) AS night_share,
       SUM(CASE WHEN u.requests >= 0.9 * a.daily_limit THEN 1 ELSE 0 END) AS days_at_limit
FROM daily_usage u
JOIN accounts a ON u.account_id = a.account_id
GROUP BY u.account_id;

-- How many accounts use the same device, and the same payment card
CREATE OR REPLACE TABLE sig_device AS
SELECT device_id, COUNT(*) AS accounts_on_device
FROM accounts
GROUP BY device_id;

CREATE OR REPLACE TABLE sig_card AS
SELECT card_id, COUNT(*) AS accounts_on_card
FROM accounts
WHERE card_id IS NOT NULL
GROUP BY card_id;

-- Prompts (real data): attack prompts and severe ones (severity 7-10 = policy violation)
CREATE OR REPLACE TABLE sig_prompts AS
SELECT account_id,
       SUM(is_injection) AS injection_prompts,
       SUM(CASE WHEN severity >= 7 THEN 1 ELSE 0 END) AS severe_prompts
FROM prompts
GROUP BY account_id;

SELECT COUNT(*) AS accounts_with_login_signals FROM sig_logins;
