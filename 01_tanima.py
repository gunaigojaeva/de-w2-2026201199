import sys
import pandas as pd

sid, table = sys.argv[1], sys.argv[2]

if table == "orders":
    df = pd.read_csv(f"orders_{sid}.csv")
    cols = ["status", "order_date", "amount"]
else:
    df = pd.read_json(f"customers_{sid}.jsonl", lines=True)
    cols = ["city", "customer_id"]

print("shape:", df.shape)
df.info()
print(df.isna().sum())
for c in cols:
    print(df[c].value_counts(dropna=False).head(15))
print("Tam dublikat sətir:", df.duplicated().sum())
print(df.sample(15, random_state=1))
print(df.describe(include="all"))