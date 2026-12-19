import glob
import sys
from datetime import date, timedelta
from decimal import Decimal

import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "duckdb:///w3.duckdb"
END_DATE = date(9999, 12, 31)


def find_file(kind):
    files = glob.glob(f"*_{kind}_*.csv")
    if len(files) != 1:
        sys.exit(f"XƏTA: '*_{kind}_*.csv' üçün {len(files)} fayl tapıldı: {files}")
    return files[0]


def read_data():
    people = pd.read_csv(find_file("people"))
    items = pd.read_csv(find_file("items"))
    events = pd.read_csv(find_file("events"))
    changes = pd.read_csv(find_file("changes"))
    events["event_date"] = pd.to_datetime(events["event_date"]).dt.date
    changes["changed_at"] = pd.to_datetime(changes["changed_at"]).dt.date
    return people, items, events, changes


def reset_tables(conn):
    # FK sırası: əvvəl fakt, sonra ölçülər
    for t in ["fact_events", "dim_person", "dim_item", "dim_branch", "dim_date"]:
        conn.execute(text(f"DROP TABLE IF EXISTS {t}"))
    with open("schema.sql", encoding="utf-8") as f:
        for stmt in f.read().split(";"):
            if stmt.strip():
                conn.execute(text(stmt))

def load_dim_date(conn, events, changes):
    d_min = min(events["event_date"].min(), changes["changed_at"].min())
    d_max = max(events["event_date"].max(), changes["changed_at"].max())
    conn.execute(text("""
        INSERT INTO dim_date (date_key, full_date, year, month, day)
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), CAST(d AS DATE),
               year(d), month(d), day(d)
        FROM range(CAST(:d_min AS DATE),
                   CAST(:d_max AS DATE) + INTERVAL 1 DAY,
                   INTERVAL 1 DAY) AS t(d)
    """), {"d_min": d_min, "d_max": d_max})


def load_dim_branch(conn, people, events, changes):
    names = sorted(set(people["branch"]) | set(events["branch"]) | set(changes["new_branch"]))
    branch_keys = {b: i for i, b in enumerate(names, start=1)}
    conn.execute(text(
        "INSERT INTO dim_branch (branch_key, branch) VALUES (:k, :b)"
    ), [{"k": k, "b": b} for b, k in branch_keys.items()])
    return branch_keys


def load_dim_item(conn, items):
    item_keys, rows = {}, []
    for i, r in enumerate(items.to_dict("records"), start=1):
        item_keys[r["item_id"]] = i
        rows.append({"k": i, "id": int(r["item_id"]), "t": r["title"],
                     "c": r["category"], "p": Decimal(str(r["price"]))})
    conn.execute(text("""
        INSERT INTO dim_item (item_key, item_id, title, category, price)
        VALUES (:k, :id, :t, :c, :p)
    """), rows)
    return item_keys


def build_person_versions(people, events, changes):
    """SCD tip 2: dəyişiklikdə köhnə versiyanı bağla, yenisini aç."""
    default_from = min(events["event_date"].min(), changes["changed_at"].min()) - timedelta(days=1)

    versions, current = [], {}
    for r in people.to_dict("records"):
        versions.append({"person_id": int(r["person_id"]), "name": r["name"],
                         "branch": r["branch"], "plan": r["plan"],
                         "valid_from": default_from, "valid_to": END_DATE})
        current[int(r["person_id"])] = len(versions) - 1

    for ch in changes.sort_values("changed_at", kind="stable").to_dict("records"):
        pid, d = int(ch["person_id"]), ch["changed_at"]
        if pid not in current:
            print(f"XƏBƏRDARLIQ: person_id={pid} people.csv-də yoxdur, dəyişiklik keçildi")
            continue
        old = versions[current[pid]]
        if d == old["valid_from"]:
            # eyni gündə ikinci dəyişiklik: həmin günün versiyasını yenilə
            old["branch"], old["plan"] = ch["new_branch"], ch["new_plan"]
            continue
        old["valid_to"] = d
        versions.append({"person_id": pid, "name": old["name"],
                         "branch": ch["new_branch"], "plan": ch["new_plan"],
                         "valid_from": d, "valid_to": END_DATE})
        current[pid] = len(versions) - 1

    for i, v in enumerate(versions, start=1):
        v["person_key"] = i
        v["is_current"] = v["valid_to"] == END_DATE
    return versions


def load_dim_person(conn, versions):
    rows = [{"k": v["person_key"], "id": v["person_id"], "n": v["name"],
             "b": v["branch"], "pl": v["plan"], "vf": v["valid_from"],
             "vt": v["valid_to"], "cur": v["is_current"]} for v in versions]
    conn.execute(text("""
        INSERT INTO dim_person
            (person_key, person_id, name, branch, plan, valid_from, valid_to, is_current)
        VALUES (:k, :id, :n, :b, :pl, :vf, :vt, :cur)
    """), rows)


def load_fact_events(conn, events, items, versions, item_keys, branch_keys):
    price = {int(r["item_id"]): Decimal(str(r["price"])) for r in items.to_dict("records")}
    by_person = {}
    for v in versions:
        by_person.setdefault(v["person_id"], []).append(v)

    rows, skipped = [], 0
    for e in events.to_dict("records"):
        d, pid, iid = e["event_date"], int(e["person_id"]), int(e["item_id"])
        match = next((v for v in by_person.get(pid, [])
                      if v["valid_from"] <= d < v["valid_to"]), None)
        if match is None or iid not in item_keys:
            skipped += 1
            continue
        qty = int(e["quantity"])
        rows.append({"id": int(e["event_id"]), "pk": match["person_key"],
                     "ik": item_keys[iid], "bk": branch_keys[e["branch"]],
                     "dk": int(d.strftime("%Y%m%d")), "q": qty,
                     "amt": (price[iid] * qty).quantize(Decimal("0.01"))})
    conn.execute(text("""
        INSERT INTO fact_events
            (event_id, person_key, item_key, branch_key, date_key, quantity, amount)
        VALUES (:id, :pk, :ik, :bk, :dk, :q, :amt)
    """), rows)
    if skipped:
        print(f"XƏBƏRDARLIQ: {skipped} hadisə yüklənmədi (versiya və ya element tapılmadı)")


def print_counts(conn):
    for t in ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_events"]:
        print(f"{t}: {conn.execute(text(f'SELECT COUNT(*) FROM {t}')).scalar()}")


if __name__ == "__main__":
    engine = create_engine(DB_URL)
    people, items, events, changes = read_data()
    versions = build_person_versions(people, events, changes)
    with engine.begin() as conn:
        reset_tables(conn)
        load_dim_date(conn, events, changes)
        branch_keys = load_dim_branch(conn, people, events, changes)
        item_keys = load_dim_item(conn, items)
        load_dim_person(conn, versions)
        load_fact_events(conn, events, items, versions, item_keys, branch_keys)
        print_counts(conn)