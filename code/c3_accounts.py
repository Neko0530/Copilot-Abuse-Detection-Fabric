# STEP 3 - One row per account, with a made-up Copilot plan (no public billing data exists)
import pandas as pd
import numpy as np
np.random.seed(42)          # same random numbers every time we run

logins = spark.table("logins").toPandas()   # the 2% sample is small enough for pandas

accounts = logins.groupby("account_id").agg(
    first_login=("login_timestamp", "min"),
    home_country=("country", "first"),
    login_count=("login_timestamp", "count")).reset_index()

n = len(accounts)
accounts["plan"] = np.random.choice(["Free", "Pro", "Business"], size=n, p=[0.55, 0.35, 0.10])
accounts["signup_date"] = accounts["first_login"].dt.normalize()
accounts["device_id"] = "DEVICE_" + accounts["account_id"].astype(str)
accounts["card_id"] = "CARD_" + accounts["account_id"].astype(str)
accounts["pattern"] = "None"          # the abuse we plant, so we can check our SQL rules later

# Shuffle the accounts that have at least 3 logins, then cut the list into 4 groups
ids = accounts[accounts["login_count"] >= 3].sample(frac=1, random_state=42).index
scripted = ids[0:1000]
evaders = ids[1000:1240]
fraud = ids[1240:1390]
injectors = ids[1390:2690]

# 1) Scripted usage: a bot calls Copilot all day (we change their usage in step 4)
accounts.loc[scripted, "pattern"] = "Scripted Usage"

# 2) Limit evasion: groups of 4 Free accounts all used from ONE device
accounts.loc[evaders, "pattern"] = "Limit Evasion"
accounts.loc[evaders, "plan"] = "Free"
accounts.loc[evaders, "device_id"] = ["SHARED_DEVICE_" + str(i // 4) for i in range(len(evaders))]

# 3) Fraud ring: groups of 6 Pro accounts paid with ONE card, all signed up the same day
accounts.loc[fraud, "pattern"] = "Fraud Ring"
accounts.loc[fraud, "plan"] = "Pro"
accounts.loc[fraud, "card_id"] = ["SHARED_CARD_" + str(i // 6) for i in range(len(fraud))]
accounts.loc[fraud, "signup_date"] = [pd.Timestamp("2025-03-01") + pd.Timedelta(days=7 * (i // 6)) for i in range(len(fraud))]

# 4) Prompt injection: these accounts send attack prompts (step 5)
accounts.loc[injectors, "pattern"] = "Prompt Injection"

# Free accounts have no card. Each plan has a daily request limit and a price.
accounts.loc[accounts["plan"] == "Free", "card_id"] = None
accounts["daily_limit"] = accounts["plan"].map({"Free": 50, "Pro": 300, "Business": 1000})
accounts["price_usd"] = accounts["plan"].map({"Free": 0, "Pro": 10, "Business": 19})

print(accounts["pattern"].value_counts())
