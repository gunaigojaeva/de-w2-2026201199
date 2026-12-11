from clean import SID, orders, cust, dirty_cust

# 3. Birləşdirmə
df = orders.merge(cust[["customer_id", "city"]], on="customer_id",
                  how="left", validate="many_to_one", indicator=True)
print(df["_merge"].value_counts())
print("Müştərisi tapılmayan sifariş:", (df["_merge"] == "left_only").sum())
df["city"] = df["city"].fillna("Naməlum")
df["month"] = df["order_date"].dt.month

# 4a. Şəhər x ay gəlir
done = df[df["status"] == "completed"]
pivot = done.pivot_table(index="city", columns="month", values="amount", aggfunc="sum").round(2)
print(pivot.to_string())
pivot.to_csv("pivot_city_month.csv")

# 4b. 1-ci və 2-ci sifariş arası günlər (tanınan müştərilər, ləğv olunanlar xaric)
valid = df[(df["_merge"] == "both") & (df["status"] != "cancelled")]
valid = valid.sort_values(["customer_id", "order_date", "order_id"])
nth = valid.groupby("customer_id").cumcount()
first = valid[nth == 0].set_index("customer_id")["order_date"]
second = valid[nth == 1].set_index("customer_id")["order_date"]
days = (second - first).dropna().dt.days
print("Median gün:", days.median(), "| müştəri sayı:", len(days))

# 4c. Ən yüksək gəlir
known = done[done["city"] != "Naməlum"]
print("Ümumi gəlir:", round(done["amount"].sum(), 2))
print("Naməlum gəlir:", round(done.loc[done["city"] == "Naməlum", "amount"].sum(), 2))
print("Ən yaxşı ay:", done.groupby("month")["amount"].sum().agg(["idxmax", "max"]).tolist())
print("Ən yaxşı şəhər:", known.groupby("city")["amount"].sum().agg(["idxmax", "max"]).tolist())
top = known.groupby(["city", "month"])["amount"].sum()
print("Ən yaxşı şəhər-ay:", top.idxmax(), round(top.max(), 2))

# Maraqlı sual: müştəri dublikatı gəliri necə dəyişir?
bad = orders.merge(dirty_cust[["customer_id"]], on="customer_id", how="left")
extra = bad.loc[bad["status"] == "completed", "amount"].sum() - done["amount"].sum()
print("Dublikat müştərilərin yaratdığı artıq gəlir:", round(extra, 2))