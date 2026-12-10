# STEP 4 - Daily Copilot usage (made-up): one row per account for each day it logged in
usage = logins[logins["login_successful"] == True].copy()
usage["usage_date"] = usage["login_timestamp"].dt.normalize()
usage = usage[["account_id", "usage_date"]].drop_duplicates()
usage = usage.merge(accounts[["account_id", "daily_limit", "pattern"]], on="account_id")
rows = len(usage)

# Normal developers: about 30 requests a day, random timing, mostly in the daytime
usage["attempted"] = np.random.poisson(30, rows)
usage["timing_regularity"] = np.random.uniform(0.0, 0.5, rows).round(2)   # 0 = human, 1 = clockwork bot
usage["night_share"] = np.random.uniform(0.0, 0.1, rows).round(2)         # share of requests 00:00-06:00
usage["client"] = np.random.choice(["VS Code", "JetBrains", "Visual Studio"], rows)

# Bots: thousands of requests, clockwork timing, lots at night, unknown client
bot = usage["pattern"] == "Scripted Usage"
usage.loc[bot, "attempted"] = np.random.randint(1500, 3000, bot.sum())
usage.loc[bot, "timing_regularity"] = np.random.uniform(0.9, 1.0, bot.sum()).round(2)
usage.loc[bot, "night_share"] = np.random.uniform(0.3, 0.6, bot.sum()).round(2)
usage.loc[bot, "client"] = "Unknown CLI"

# Limit evaders: always stop just under the Free limit of 50
evader = usage["pattern"] == "Limit Evasion"
usage.loc[evader, "attempted"] = np.random.randint(46, 51, evader.sum())

# The plan limit blocks anything above it
usage["requests"] = usage[["attempted", "daily_limit"]].min(axis=1)
usage["blocked_requests"] = usage["attempted"] - usage["requests"]
usage = usage[["account_id", "usage_date", "requests", "blocked_requests", "timing_regularity", "night_share", "client"]]
print("Usage rows:", len(usage))
