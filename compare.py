import sys
import time
import pandas as pd
import polars as pl
from clean import CITY_MAP, DATE_MAX, OUTLIER_LIMIT

SID = sys.argv[1] if len(sys.argv) > 1 else "2026201199"


def run_pandas():
    o = pd.read_csv(f"orders_{SID}.csv").drop_duplicates()
    o["status"] = o["status"].str.lower()
    o["amount"] = pd.to_numeric(o["amount"], errors="coerce")
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[(o["amount"] > 0) & (o["amount"] <= OUTLIER_LIMIT) & (o["order_date"] <= DATE_MAX)]
    c = pd.read_json(f"customers_{SID}.jsonl", lines=True).drop_duplicates(subset="customer_id")
    c["city"] = c["city"].str.strip().str.lower().map(CITY_MAP)
    df = o[o["status"] == "completed"].merge(
        c[["customer_id", "city"]], on="customer_id", how="left", validate="many_to_one")
    df["city"] = df["city"].fillna("Naməlum")
    df["month"] = df["order_date"].dt.month
    return df.groupby(["city", "month"])["amount"].sum()


def build_lazy():
    o = (
        pl.scan_csv(f"orders_{SID}.csv", infer_schema_length=0)  # hamısı mətn kimi
        .unique()
        .with_columns(
            pl.col("customer_id").cast(pl.Int64),
            pl.col("status").str.to_lowercase(),
            pl.col("amount").cast(pl.Float64, strict=False),  # N/A -> null
            pl.col("order_date").str.to_date("%d.%m.%Y"),
        )
        .filter(
            pl.col("amount") > 0,
            pl.col("amount") <= OUTLIER_LIMIT,
            pl.col("order_date") <= DATE_MAX.date(),
            pl.col("status") == "completed",
        )
    )
    c = (
        pl.scan_ndjson(f"customers_{SID}.jsonl")
        .unique(subset="customer_id")
        .select(
            "customer_id",
            pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(CITY_MAP),
        )
    )
    return (
        o.join(c, on="customer_id", how="left", validate="m:1")
        .with_columns(
            pl.col("city").fill_null("Naməlum"),
            pl.col("order_date").dt.month().alias("month"),
        )
        .group_by("city", "month")
        .agg(pl.col("amount").sum())
    )


def measure(func):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        func()
        times.append(time.perf_counter() - start)
    return sum(times) / 3


# Nəticələrin eyniliyini yoxla
a = {(city, int(m)): round(v, 2) for (city, m), v in run_pandas().items()}
b = {(r["city"], r["month"]): round(r["amount"], 2) for r in build_lazy().collect().to_dicts()}
assert a.keys() == b.keys(), "xanalar fərqlidir"
assert all(abs(a[k] - b[k]) < 0.02 for k in a), "məbləğlər fərqlidir"
print("pandas və Polars nəticələri eynidir:", len(a), "xana")

print(build_lazy().collect().pivot(on="month", index="city", values="amount").sort("city"))
tp = measure(run_pandas)
tl = measure(lambda: build_lazy().collect())
print(f"pandas: {tp:.4f} s | Polars: {tl:.4f} s | fərq: {tp / tl:.1f} dəfə")
print(build_lazy().explain(optimized=True))