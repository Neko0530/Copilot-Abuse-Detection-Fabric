# STEP 6 - Save the three new tables to the lakehouse
spark.createDataFrame(accounts).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("accounts")
spark.createDataFrame(usage).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("daily_usage")
spark.createDataFrame(prompts).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("prompts")
print("Saved: accounts, daily_usage, prompts")
