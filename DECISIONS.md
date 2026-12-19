# Qərar jurnalı

## 1. Dənəvərlik
- **Seçim:** Fakt cədvəlinin bir sətri = `events.csv`-nin bir sətri (bir şəxsin bir filialda bir elementi müəyyən miqdarda istifadəsi).
- **Rədd edilən:** Gündəlik yekun cədvəl.
- **Səbəb:** Yekunda element və şəxs detalları itir, top-3 və SCD 2 hesabatları mümkün olmur.

## 2. Surroqat açar
- **Seçim:** `person_key`, `item_key`, `date_key`.
- **Rədd edilən:** `person_id` və `item_id` biznes açarlarını PK etmək.
- **Səbəb:** SCD 2-də eyni `person_id` bir neçə versiyada təkrarlanır, biznes açarı unikal qalmır.

## 3. SCD tipi
- **Seçim:** `dim_person` üçün tip 2 (`branch` və `plan` dəyişəndə yeni sətir).
- **Rədd edilən:** Tip 1 (köhnə dəyərin üzərinə yazmaq).
- **Səbəb:** Tip 1 tarixi gəliri şəxsin yeni filialına yazar və keçmiş hesabatları təhrif edir.

## 4. Gəlirin saxlanması
- **Seçim:** `amount = quantity * price` yükləmə zamanı hesablanıb faktda saxlanır.
- **Rədd edilən:** Hər sorğuda `quantity * price` hesablamaq.
- **Səbəb:** Qiymət sonradan dəyişsə, tarixi gəlir dəyişməsin; sorğular da sadələşir.