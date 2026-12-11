Həftə 2 hesabatı, ID 2026201199
3 şübhəli məqam
Sifarişlərdə 378 tam dublikat sətir var.
amount sütunu mətn kimi oxunur, çünki içində "N/A" var.
4 şəhər 11 fərqli formada yazılıb.
Sətir sayı

Sifarişlər: 61577 -> 60468. Müştərilər: 2219 -> 2199.

Atılan qrup	Say	Səbəb
Sifariş dublikatı	378	eyni sətir təkrarlanıb
N/A məbləğ	194	gəlir hesablanmır
Mənfi məbləğ	297	satış mənfi ola bilməz
2026-dan sonrakı tarix	115	gələcək tarix
Outlier (> 2000 AZN)	125	süni böyük dəyər
Müştəri dublikatı	20	customer_id təkrarlanıb
Outlier

Silindi. 500-dən böyük məbləğlərdə aydın boşluq var: kiçik qrup 766-da bitir, növbəti dəyər 2185-dir. Ona görə hədd 2000 AZN seçildi.

Birləşdirmə

902 sifarişin müştərisi tapılmadı. Silinmədi, "Naməlum" şəhəri ilə saxlanıldı.

Analitika
Pivot: pivot_city_month.csv
Ümumi tamamlanmış gəlir: 1381023.93 AZN (Naməlum: 19468.28)
1-ci və 2-ci sifariş arası median: 12 gün (2199 müştəri)
Ən yaxşı ay: sentyabr, 119113.48 AZN
Ən yaxşı şəhər: Sumqayıt, 354491.17 AZN
Ən yaxşı şəhər-ay: Sumqayıt, iyun, 31991.93 AZN
Müştəri dublikatları silinməsəydi, gəlir 12582.57 AZN artıq görünərdi.
pandas və Polars

Təmizləmə + 4(a), 3 ölçmənin ortası:

Kitabxana	Vaxt (s)
pandas	0.1124
Polars lazy	0.0278

Polars təxminən 4.0 dəfə sürətli oldu. Hər iki versiyanın nəticəsi eynidir (60 xana).

explain(optimized=True)
AGGREGATE[maintain_order: false]
  [col("amount").sum()] BY [col("city"), col("month")]
  FROM
  simple π 3/3 ["city", "month", "amount"]
     WITH_COLUMNS:
     [col("city").fill_null(["Naməlum"]), col("order_date").dt.month().alias("month")] 
      simple π 3/3 ["order_date", "amount", "city"]
        LEFT JOIN:
        LEFT PLAN ON: [col("customer_id")]
          simple π 3/3 ["order_date", "amount", ... 1 other column]
            FILTER (((col("amount") > 0.0) & (col("amount") <= 2000.0)) & (col("order_date") <= 2026-12-31)) & (col("status") == "completed")
            FROM
              simple π 4/4 ["order_date", "amount", ... 2 other columns]
                 WITH_COLUMNS:
                 [col("customer_id").strict_cast(Int64), col("status").str.to_lowercase(), col("amount").cast(Float64), col("order_date").str.strptime(["raise"])] 
                  simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                    UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                      Csv SCAN [orders_2026201199.csv]
                      PROJECT */5 COLUMNS
                      ESTIMATED ROWS: 66516
        RIGHT PLAN ON: [col("customer_id")]
          SELECT [col("customer_id"), col("city").str.strip_chars([null]).str.to_lowercase().replace_strict([["bakı", "baku", … "lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])]
            UNIQUE[maintain_order: false, keep_strategy: Any] BY Some(["customer_id"])
              NDJson SCAN [customers_2026201199.jsonl]
              PROJECT 2/4 COLUMNS
        END LEFT JOIN

Plandan görünən: müştəri faylından 4 sütundan yalnız 2-si oxunur (PROJECT 2/4), sifarişlərin bütün filtrləri isə bir FILTER addımında birləşib və join-dan əvvəl icra olunur.

Sınadığım məsləhətlər
df.sample(15, random_state=1): faylın müxtəlif yerlərindəki sətirləri göstərdi.
df.describe(include="all"): bütün sütunların ümumi profilini bir əmrlə verdi.