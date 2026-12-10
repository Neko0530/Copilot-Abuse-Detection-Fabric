%%sql
-- STEP 12 - The honest test: real takeover labels vs the rule "attacker IP + 2 or more countries"
SELECT confirmed_takeover,
       COUNT(*) AS accounts,
       SUM(CASE WHEN attack_ip_login = 1 AND countries >= 2 THEN 1 ELSE 0 END) AS caught_by_rule
FROM account_flags
GROUP BY confirmed_takeover;
