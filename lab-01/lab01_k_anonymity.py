import pandas as pd

df = pd.read_csv("healthcare_synthetic_100.csv", dtype={"pin_code": str})
df = df[["age", "gender", "pin_code", "diagnosis"]]


def age_band_5(age):
    low = (age // 5) * 5
    return str(low) + "-" + str(low + 4)


def age_band_10(age):
    low = (age // 10) * 10
    return str(low) + "-" + str(low + 9)


# Level 0 = original, Level 1 = pin "50****", Level 2 = age "20-24" band + pin "50****"
def generalize(data, level):
    out = data.copy()
    if level >= 1:
        out["pin_code"] = out["pin_code"].str[:2] + "****"
    if level >= 2:
        out["age"] = out["age"].apply(age_band_5)
    return out


# Question 1: Brute force K-Anonymization for k = 2, 3, 4
print("--- Question 1: Brute Force K-Anonymization ---")
for k in (2, 3, 4):
    for level in range(3):
        anon = generalize(df, level)
        sizes = anon.groupby(["age", "gender", "pin_code"]).size()
        print(f"k={k}, level={level}: groups={len(sizes)}, min size={sizes.min()}")
        if sizes.min() >= k:
            print(f"Selected level {level} for k={k}. Sample classes:")
            print(sizes.head(4))
            anon.to_csv(f"result/k{k}_anonymized.csv", index=False)
            print()
            break


# Question 2: Full Domain Generalization (one fixed mapping for all rows)
print("--- Question 2: Full Domain Generalization ---")
gen = df.copy()
gen["age"] = gen["age"].apply(age_band_10)
gen["pin_code"] = gen["pin_code"].str[:3] + "***"

sizes = gen.groupby(["age", "gender", "pin_code"]).size()
print(f"groups={len(sizes)}, min size={sizes.min()}, max size={sizes.max()}")
print("Sample classes:")
print(sizes.head(4))
gen.to_csv("result/full_domain_generalized.csv", index=False)
