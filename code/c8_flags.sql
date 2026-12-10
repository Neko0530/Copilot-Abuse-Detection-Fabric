%%sql
-- STEP 8 - One row per account with a 1/0 flag for each abuse type
CREATE OR REPLACE TABLE account_flags AS
SELECT a.account_id, a.plan, a.home_country, a.signup_date, a.price_usd, a.pattern,
       l.logins, l.countries, l.attack_ip_login, l.confirmed_takeover,
       COALESCE(u.active_days, 0) AS active_days,
       COALESCE(u.requests, 0) AS requests,
       COALESCE(u.blocked_requests, 0) AS blocked_requests,
       COALESCE(p.injection_prompts, 0) AS injection_prompts,
       CASE WHEN l.confirmed_takeover = 1 OR (l.attack_ip_login = 1 AND l.countries >= 2) THEN 1 ELSE 0 END AS credential_misuse,
       CASE WHEN s.shared_days >= 1 THEN 1 ELSE 0 END AS account_sharing,
       CASE WHEN u.timing_regularity >= 0.8 AND u.blocked_requests > 0 THEN 1 ELSE 0 END AS scripted_usage,
       CASE WHEN d.accounts_on_device >= 3 AND u.days_at_limit >= 1 THEN 1 ELSE 0 END AS limit_evasion,
       CASE WHEN c.accounts_on_card >= 3 THEN 1 ELSE 0 END AS coordinated_fraud,
       CASE WHEN p.injection_prompts >= 3 THEN 1 ELSE 0 END AS prompt_injection,
       CASE WHEN p.severe_prompts >= 1 THEN 1 ELSE 0 END AS policy_violation
FROM accounts a
JOIN sig_logins l ON a.account_id = l.account_id
LEFT JOIN sig_sharing s ON a.account_id = s.account_id
LEFT JOIN sig_usage u ON a.account_id = u.account_id
LEFT JOIN sig_device d ON a.device_id = d.device_id
LEFT JOIN sig_card c ON a.card_id = c.card_id
LEFT JOIN sig_prompts p ON a.account_id = p.account_id;

-- STEP 9 - Risk score (points per flag, max 100), risk tier and the main abuse type
CREATE OR REPLACE TABLE account_risk AS
SELECT *,
       CASE WHEN risk_score >= 50 THEN 'High'
            WHEN risk_score >= 25 THEN 'Medium'
            WHEN risk_score > 0 THEN 'Low'
            ELSE 'Clean' END AS risk_tier,
       CASE WHEN credential_misuse = 1 THEN 'Credential / Token Misuse'
            WHEN coordinated_fraud = 1 THEN 'Coordinated Fraud'
            WHEN scripted_usage = 1 THEN 'Scripted Usage'
            WHEN prompt_injection = 1 THEN 'Prompt Injection'
            WHEN limit_evasion = 1 THEN 'Limit Evasion'
            WHEN account_sharing = 1 THEN 'Account Sharing'
            WHEN policy_violation = 1 THEN 'Policy Violation'
            ELSE 'No Abuse' END AS main_abuse_type
FROM (SELECT *,
             LEAST(100, credential_misuse * 35 + coordinated_fraud * 30 + scripted_usage * 30
                      + prompt_injection * 25 + limit_evasion * 25 + account_sharing * 15
                      + policy_violation * 15) AS risk_score
      FROM account_flags) t;

-- STEP 10 - A simple list of (account, abuse type), so one account can count under several types
CREATE OR REPLACE TABLE account_abuse AS
SELECT account_id, 'Credential / Token Misuse' AS abuse_type FROM account_flags WHERE credential_misuse = 1
UNION ALL
SELECT account_id, 'Account Sharing' FROM account_flags WHERE account_sharing = 1
UNION ALL
SELECT account_id, 'Scripted Usage' FROM account_flags WHERE scripted_usage = 1
UNION ALL
SELECT account_id, 'Limit Evasion' FROM account_flags WHERE limit_evasion = 1
UNION ALL
SELECT account_id, 'Coordinated Fraud' FROM account_flags WHERE coordinated_fraud = 1
UNION ALL
SELECT account_id, 'Prompt Injection' FROM account_flags WHERE prompt_injection = 1
UNION ALL
SELECT account_id, 'Policy Violation' FROM account_flags WHERE policy_violation = 1;

SELECT risk_tier, COUNT(*) AS accounts FROM account_risk GROUP BY risk_tier ORDER BY accounts;
