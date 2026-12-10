# STEP 2 - Read the big login file with Spark and keep a 2% sample as the "logins" table
raw = spark.read.csv("Files/rba-dataset.csv", header=True)
raw.createOrReplaceTempView("raw_logins")

logins = spark.sql("""
SELECT CAST(`User ID` AS BIGINT)                  AS account_id,
       CAST(`Login Timestamp` AS TIMESTAMP) + INTERVAL 5 YEARS AS login_timestamp,  -- 2020 dates -> 2025
       `IP Address`                              AS ip_address,
       Country                                   AS country,
       City                                      AS city,
       `Device Type`                             AS device_type,
       CAST(`Login Successful` AS BOOLEAN)       AS login_successful,
       CAST(`Is Attack IP` AS BOOLEAN)           AS is_attack_ip,
       CAST(`Is Account Takeover` AS BOOLEAN)    AS is_account_takeover
FROM raw_logins
WHERE CAST(`User ID` AS BIGINT) % 50 = 0          -- keep 2% of users
   OR `User ID` IN (SELECT `User ID` FROM raw_logins WHERE `Is Account Takeover` = 'True')  -- plus every hacked user
""")

logins.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("logins")
print("Logins kept:", spark.table("logins").count())
