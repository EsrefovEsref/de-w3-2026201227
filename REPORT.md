# Həftə 3 — Ulduz Sxemi (Star Schema) və Analitik SQL Hesabatı
- **Tələbə:** Əşrəf Əşrəfov
- **Tələbə ID:** `2026201227`
- **Qrup:** `M656a3`
- **Biznes Domeni:** Onlayn Kurs (`tələbə`, `kurs`, `qeydiyyat`)
- **Filiallar:** `Nərimanov`, `Yasamal`, `Nəsimi`
- **Baza mühərriki:** DuckDB + SQLAlchemy (`onlayn_kurs_dw.duckdb`) 
## 1. Domenin təhlili və fakt cədvəlinin dənəvərliyi (Grain) 
 Onlayn kurs platforması Bakının üç filialı (**Nərimanov**, **Yasamal**, **Nəsimi**) üzrə tələbələrə dörd kateqoriyada (`A`, `B`, `C`, `D`) müxtəlif qiymətli kurslara qeydiyyat xidməti göstərir. Tələbələr `standart` və ya `premium` abunəlik planı ilə sistemdə qeydiyyatda olur və zamanla bağlı olduqları filialı və ya abunəlik planını dəyişə bilirlər. Hər qeydiyyat hadisəsində hansı tələbənin, hansı filialda, hansı kursa, hansı tarixdə və neçə ədəd qeydiyyat (`quantity`) etdiyi qeydə alınır
 . **Fakt cədvəlinin dənəvərliyi (Grain):** `fact_enrollments` cədvəlindəki hər bir sətir konkret bir tələbənin, konkret bir tarixdə, konkret bir filialda, konkret bir kurs üzrə etdiyi **bir qeydiyyat əməliyyatını** (`event_id`) təmsil edir. 
 
 ## 2. Ulduz sxemi (Star Schema) və DDL
 Sxem 1 fakt (`fact_enrollments`) və 4 ölçü (`dim_date`, `dim_person`, `dim_item`, `dim_branch`) cədvəlindən ibarətdir (`schema.sql`). Bütün cədvəllərdə `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE` və `CHECK` (`quarter`, `month`, `day`, `day_of_week`, `plan`, `category`, `price > 0`, `quantity > 0`, `unit_price > 0`, `total_amount > 0`) məhdudiyyətləri tətbiq edilmişdir.

 ## 3. Data Profiling və Yükləmə (ETL) nəticələri 
 
 `profile_data.py` yoxlaması bütün 4 CSV faylında **0 NULL**, **0 dublikat** və **0 yetim (orphan) xarici açar** olduğunu təsdiqlədi (`items.price`: `2.54 .. 39.83`, orta `20.37`; `events.quantity`: `1 .. 4`, orta `2.51`). `load_data.py` skripti bütün cədvəlləri SQLAlchemy parametrli sorğuları ilə yüklədi və `dim_date` cədvəlini DuckDB `range()` ilə tək sorğuda (`2026-01-01 .. 2026-1128`) doldurdu.

 | Cədvəl             | İlkin yükləmə sətir sayı | SCD Type 2 sonrası sətir sayı |
 | ------------------ | -----------------------: | ----------------------------: |
 | `dim_date`         | 332                      | 332                           |
 | `dim_branch`       | 3                        | 3                             |
 | `dim_person`       | 800                      | 855                           |
 | `dim_item`         | 300                      | 300                           |
 | `fact_enrollments` | 25,000                   | 25,000                        |

 ## 4. SCD Type 2 tətbiqi
 `onlayn_kurs_changes_2026201227.csv` faylındakı **67** dəyişiklik tarixə görə sıralanaraq `dim_person` cədvəlinə tətbiq edildi:- Yeni SCD Type 2 versiyası: **55**- Real dəyişiklik yaratmayan (skip): **11**- Eyni tarixdə yeniləmə: **1**- `dim_person` cəmi: **855 sətir** (`fact_enrollments` 25,000 sətir tarixi `person_sk` ilə yenidən bağlandı). 
 
 Ən çox dəyişiklik olan tələbənin bütün versiyaları (`queries/scd2_most_changed_person.sql`)

{ person_sk:51 , person_id : 51 , name : tələbə_51 , branch : Nərimanov, plan : standart ,valid_from : 2026-01-01, valid_to : 2026-05-31, is_current : False}

{ person_sk: 801  , person_id : 51 , name : tələbə_51 , branch : Nəsimi, plan : standart ,valid_from : 2026-06-01, valid_to : 2026-09-30 , is_current : False}

{ person_sk:835 , person_id : 51 , name : tələbə_51 , branch : Nərimanov, plan : standart ,valid_from : 2026-10-01, valid_to : 9999-12-31, is_current : True}

## 5. Analitik SQL sorğuları 

### 5.1. Filial üzrə aylıq hadisə sayı və gəlir (`monthly_branch_events_revenue.sql`) 
Ümumi **33 sətir** (11 ay × 3 filial; ilk 6 sətir):

|branch_name| year |month|month_name| event_count | total_enroll | total_revenue |
| Nərimanov | 2026 | 1   | January  | 734         | 1,893        | 39,768.02     |
| Nəsimi    | 2026 | 1   | January  | 746         | 1,858        | 39,176.07     |
| Yasamal   | 2026 | 1   | January  | 782         | 1,942        | 39,430.83     |
| Nərimanov | 2026 | 2   | February | 768         | 1,945        | 39,073.24     | 
| Nəsimi    | 2026 | 2   | February | 732         | 1,816        | 36,375.10     | 
| Yasamal   | 2026 | 2   | February | 766         | 1,974        | 40,078.84     |

### 5.2. Hər ayın TOP-3 kursu (`queries/top3_items_per_month.sql`) 
**Seçim əsaslandırması:** `DENSE_RANK()` seçilmişdir, çünki bərabər gəlirli kurslar olduqda `RANK()` növbəti sıra nömrəsini atlayır (`1, 2, 2, 4`), `DENSE_RANK()` isə ardıcıl pillələri (`1, 2, 2, 3`) qoruyur. Filtrasiya DuckDB `QUALIFY` ilə alt sorğusuz yazılmışdır (ilk 6 sətir):

| year | month | revenue_rank | title    | category | enrollments_count | total_revenue |
| 2026 | 1     | 1            | kurs_23  | A        | 45                | 1,387.80      | 
| 2026 | 1     | 2            | kurs_156 | A        | 38                | 1,274.90      | 
| 2026 | 1     | 3            | kurs_254 | A        | 34                | 1,247.80      | 
| 2026 | 2     | 1            | kurs_213 | D        | 41                | 1,303.39      | 
| 2026 | 2     | 2            | kurs_233 | C        | 33                | 1,267.20      | 
| 2026 | 2     | 3            | kurs_156 | A        | 36                | 1,207.80      |


### 5.3. Filial üzrə aylıq artım faizi (`queries/05c_monthly_growth_lag.sql`) 
`LAG()` və sıfıra bölmədən qorunmaq üçün `NULLIF()` istifadə edilmişdir (Nərimanov filialı üzrə ilk 6 ay):

| branch_name | year | month | total_revenue | prev_month_revenue | growth_pct |
| Nərimanov   | 2026 | 1     | 39,768.02     | NULL               | NULL       | 
| Nərimano    | 2026 | 2     | 39,073.24     | 39,768.02          | -1.75%     | 
| Nərimanov   | 2026 | 3     | 40,549.28     | 39,073.24          | +3.78%     | 
| Nərimanov   | 2026 | 4     | 39,891.27     | 40,549.28          | -1.62%     | 
| Nərimanov   | 2026 | 5     | 37,512.31     | 39,891.27          | -5.96%     | 
| Nərimanov   | 2026 | 6     | 38,112.16     | 37,512.31          | +1.60%     |

### 5.4. Heç vaxt istifadə olunmamış kurslar (`queries/unused_items.sql`) 
`LEFT JOIN ... WHERE f.item_sk IS NULL` anti-join sorğusu **0 sətir** qaytardı (`6.55 ms`) — 300 kurs üzrə 25,000 bərabər paylanmış təsadüfi qeydiyyatda bütün kurslara ən azı bir dəfə qeydiyyat olmuşdur.

### 5.5. SCD Type 2 vs SCD Type 1 filial gəlir müqayisəsi (`queries/revenue_scd2_vs_scd1.sql`)

| branch_name | scd2_revenue     | scd1_revenue     | revenue_diff |
| Nərimanov   | 441,312.06       | 444,133.86       | -2,821.80    | 
| Nəsimi      | 427,391.90       | 423,862.62       | +3,529.28    | 
| Yasamal     | 419,287.32       | 419,994.80       | -707.48      | 
| **Cəm**     | **1,287,991.28** | **1,287,991.28** | **0.00**     |

**Səbəb və idarəetmə şərhi:** 
SCD 1 tələbənin sonradan filial dəyişməsini bütün keçmiş qeydiyyatlara şamil etdiyi üçün tarixi filial gəlirlərini təhrif edir. Maliyyə auditi və tarixi filial performansı rəhbəri üçün **SCD 2**, cari tələbə portfelinin ümumi dəyərini (LTV) ölçən CRM rəhbəri üçün isə **SCD 1** yanaşması uyğundur.


## 6. SQL Injection demosu (`sql_injection_demo.py`) 
Lokal `onlayn_kurs_dw.duckdb` bazasında `"' OR '1'='1"` girişi ilə test:- **Zəif versiya (string concatenation):** Bütün 3 filialın məlumatları sızdı (`Nərimanov: 8,283 / 425,996.63`, `Nəsimi: 8,467 / 439,826.29`, `Yasamal: 8,250 / 422,168.36`).- **Təhlükəsiz versiya (parametrli `:branch_name`):** Giriş yalnız mətn dəyəri kimi emal olunduğu üçün hücum bloklandı (`[]` — 0 sətir).
