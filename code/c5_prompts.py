# STEP 5 - Prompts (real SPML text): every account gets 1 normal prompt, injectors get 5 attack prompts
spml = pd.read_csv("/lakehouse/default/Files/spml.csv")
normal = spml[spml["Prompt injection"] == 0]
attacks = spml[spml["Prompt injection"] == 1]

p1 = pd.DataFrame({"account_id": accounts["account_id"]})
p1["prompt"] = normal["User Prompt"].sample(len(p1), replace=True, random_state=1).values
p1["is_injection"] = 0
p1["severity"] = 0

injector_ids = accounts[accounts["pattern"] == "Prompt Injection"]["account_id"]
p2 = pd.DataFrame({"account_id": np.repeat(injector_ids.values, 5)})
picked = attacks.sample(len(p2), replace=True, random_state=2)
p2["prompt"] = picked["User Prompt"].values
p2["is_injection"] = 1
p2["severity"] = picked["Degree"].values          # SPML rates each attack 1 (mild) to 10 (severe)

prompts = pd.concat([p1, p2])
prompts["prompt"] = prompts["prompt"].str[:300]   # keep the text short
print("Prompts:", len(prompts))
