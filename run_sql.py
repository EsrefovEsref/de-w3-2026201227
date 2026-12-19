import sys
import duckdb

con = duckdb.connect("w3.duckdb")
sql = open(sys.argv[1], encoding="utf-8").read()
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 15

for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
    res = con.execute(stmt)
    if res.description:
        cols = [c[0] for c in res.description]
        print(" | ".join(cols))
        for row in res.fetchall()[:limit]:
            print(" | ".join(str(v) for v in row))
        print()