%%sql
-- STEP 11 - Did the rules find the abuse we planted? (one row per planted pattern)
SELECT pattern,
       COUNT(*) AS accounts,
       SUM(scripted_usage) AS flagged_scripted,
       SUM(limit_evasion) AS flagged_evasion,
       SUM(coordinated_fraud) AS flagged_fraud,
       SUM(prompt_injection) AS flagged_injection
FROM account_flags
GROUP BY pattern;
