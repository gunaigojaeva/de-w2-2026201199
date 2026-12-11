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

# 5. Vaxtında olma: gələcək tarixli sifarişlər
n = len(orders)
orders = orders.assign(order_date=pd.to_datetime(orders["order_date"], format="%d.%m.%Y"))
orders = orders[orders["order_date"] <= DATE_MAX]
add_log("vaxtında olma: gələcək tarix", n, len(orders), n - len(orders), "tarix 2026-cı ildən sonradır")

# 6. Dəqiqlik: süni böyüdülmüş məbləğlər
n = len(orders)
orders = orders[orders["amount"] <= OUTLIER_LIMIT]
add_log("dəqiqlik: outlier", n, len(orders), n - len(orders), f"məbləğ > {OUTLIER_LIMIT} AZN")

# 7. Müştərilər: təkrarlanan customer_id
dirty_cust = cust.copy()  # dublikatın təsirini ölçmək üçün
n = len(cust)
cust = cust.drop_duplicates(subset="customer_id").copy()
add_log("unikallıq: müştəri dublikatı", n, len(cust), n - len(cust), "customer_id unikal olmalıdır")

# 8. Ardıcıllıq: şəhər adları
CITY_MAP = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}
n = len(cust)
new_city = cust["city"].str.strip().str.lower().map(CITY_MAP)
assert new_city.notna().all(), "tanınmayan şəhər var"
changed = (cust["city"] != new_city).sum()
cust["city"] = new_city
add_log("ardıcıllıq: şəhər", n, len(cust), changed, "11 yazılış -> 4 şəhər")

# 9. Ardıcıllıq: telefon formatı, boş email saxlanılır
n = len(cust)
digits = cust["phone"].str.replace(r"\D", "", regex=True)
new_phone = "+994" + digits.str.replace(r"^(994|0)", "", regex=True)
changed = (cust["phone"] != new_phone).sum()
cust["phone"] = new_phone
add_log("ardıcıllıq: telefon", n, len(cust), changed, "vahid +994XXXXXXXXX formatı")
add_log("tamlıq: boş email", n, len(cust), cust["email"].isna().sum(), "saxlanıldı, analizdə istifadə olunmur")