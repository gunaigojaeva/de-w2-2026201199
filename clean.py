import csv
import sys
import pandas as pd

SID = sys.argv[1] if len(sys.argv) > 1 else "2026201199"

# Qaydalar (müdafiədə dəyişmək üçün bir yerdə)
DATE_MAX = pd.Timestamp("2026-12-31")
OUTLIER_LIMIT = 2000

orders = pd.read_csv(f"orders_{SID}.csv")
cust = pd.read_json(f"customers_{SID}.jsonl", lines=True)
log = []


def add_log(step, before, after, affected, reason):
    """Addımı jurnala yazır və faylı yeniləyir."""
    log.append([step, before, after, affected, reason])
    with open("cleaning_log.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"])
        w.writerows(log)
    print(f"{step}: {before} -> {after} (təsir: {affected})")


# 1. Unikallıq: tam təkrarlanan sifarişlər
n = len(orders)
orders = orders.drop_duplicates()
add_log("unikallıq: sifariş dublikatı", n, len(orders), n - len(orders), "eyni sətir iki dəfə yazılıb")


# 2. Ardıcıllıq: status yazılışı
n = len(orders)
changed = (orders["status"] != orders["status"].str.lower()).sum()
orders["status"] = orders["status"].str.lower()
add_log("ardıcıllıq: status", n, len(orders), changed, "Completed -> completed")

# 3. Tamlıq: məbləği olmayan sifarişlər (N/A)
n = len(orders)
orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
orders = orders.dropna(subset=["amount"])
add_log("tamlıq: boş məbləğ", n, len(orders), n - len(orders), "məbləğ N/A, gəlir hesablanmır")

# 4. Düzgünlük: mənfi və sıfır məbləğ
n = len(orders)
orders = orders[orders["amount"] > 0]
add_log("düzgünlük: mənfi məbləğ", n, len(orders), n - len(orders), "satış məbləği müsbət olmalıdır")