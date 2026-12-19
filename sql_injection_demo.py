from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///w3_injection_test.duckdb")


def find_by_branch_unsafe(conn, branch):
    """ZƏİF: giriş birbaşa SQL mətninə birləşdirilir."""
    sql = f"SELECT person_id, name, branch FROM dim_person WHERE branch = '{branch}'"
    print("   İşləyən SQL:", sql)
    return conn.execute(text(sql)).fetchall()


def find_by_branch_safe(conn, branch):
    """DÜZGÜN: giriş parametr kimi ötürülür, SQL-in tərkibinə qarışmır."""
    sql = "SELECT person_id, name, branch FROM dim_person WHERE branch = :b"
    return conn.execute(text(sql), {"b": branch}).fetchall()


INPUTS = [
    ("Normal giriş", "Yasamal"),
    ("Hücum 1 (həmişə doğru şərt)", "x' OR '1'='1"),
    ("Hücum 2 (başqa cədvəlin datası)",
     "x' UNION SELECT item_id, title, category FROM dim_item --"),
]


def show(rows):
    print(f"   Sətir sayı: {len(rows)}")
    for r in rows[:3]:
        print("   ", tuple(r))


with engine.connect() as conn:
    print(conn.execute(text("SHOW ALL TABLES")).fetchall())
    total = conn.execute(text("SELECT COUNT(*) FROM dim_person")).scalar()
    print(f"dim_person-da cəmi {total} sətir var\n")

    print("=== 1) ZƏİF funksiya (sətir birləşdirmə) ===")
    for label, value in INPUTS:
        print(f"-> {label}: {value!r}")
        show(find_by_branch_unsafe(conn, value))

    print("\n=== 2) DÜZƏLDİLMİŞ funksiya (parametrli sorğu) ===")
    for label, value in INPUTS:
        print(f"-> {label}: {value!r}")
        show(find_by_branch_safe(conn, value))