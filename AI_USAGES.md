# Süni intellektin istifadəsi (AI_USAGE.md)

- **Tələbə:** Əşrəf Əşrəfov
- **Tələbə ID:** `2026201227`
- **Qrup:** `M656a3`


Bu tapşırıqda süni intellekt köməkçisindən (Claude) istifadə etmişəm. Aşağıda harada və necə istifadə etdiyim yazılıb.

## Harada istifadə etdim


1 Tapşırığın analizi və plan 
- **AI rolu** PDF tapşırığını addımlara böldü, vaxt bölgüsü təklif etdi 
- **Mənim işim** Planı oxuyub işi ardıcıllıqla etdim 

2 Sxem və DDL (`schema.sql`)
- **AI rolu** Ulduz sxemi və DDL layihəsi təklif etdi 
- **Mənim işim** CSV sütunlarına uyğunlaşdırdım, kağızda **əllə çəkdim**, DuckDB-də işlətdim 


3 Yükləmə (`load.py`)
- **AI rolu** Kodun ilk variantını yazdı (SCD2 daxil) 
- **Mənim işim** Öz CSV fayllarım üzərində işlətdim, xətaları düzəltdim (`reset_tables` və FK xətası)


4 Analitik sorğular
- **AI rolu** Sorğuların ilk variantlarını yazdı 
- **Mənim işim** İşlətdim, nəticələri yoxladım, izah edə bildiyimi təsdiqlədim

5  SQL injection (`sql_injection_demo.py`)
- **AI rolu**  Nümayiş kodunu yazdı
- **Mənim işim** Lokal bazada işlətdim, boş baza xətasını düzəltdim, çıxışı saxladım 


Hər sorğunu və kod hissəsini müdafiədə izah etməyə hazıram: SCD2 join şərti (`valid_from <= d < valid_to`), `RANK` / `DENSE_RANK` / `ROW_NUMBER` fərqi, `LAG`, anti-join, SCD1 və SCD2 gəlir fərqinin səbəbi, parametrli sorğunun injection-dan necə qoruduğu. İzah edə bilmədiyim sorğu mənim işim sayılmasın.
