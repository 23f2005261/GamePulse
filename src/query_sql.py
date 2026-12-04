"""Load the processed star schema into SQLite and run the portfolio queries."""
import csv
import sqlite3
from preprocessing import DIMS, OUT, ROOT


def main():
    with sqlite3.connect(":memory:") as db:
        db.executescript((ROOT / "sql/schema.sql").read_text())
        for name in [*(f"Dim_{dim}" for dim in DIMS), "Fact_Game_Sales"]:
            with (OUT / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
                records = csv.reader(handle)
                columns = next(records)
                markers = ", ".join("?" for _ in columns)
                db.executemany(f"INSERT INTO {name} ({', '.join(columns)}) VALUES ({markers})",
                               ([v if v != "" else None for v in row] for row in records))
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        fact = db.execute("SELECT COUNT(*), ROUND(SUM(Global_Sales), 2) FROM Fact_Game_Sales").fetchone()
        regional = db.execute("SELECT COUNT(*), ROUND(SUM(Regional_Sales), 2) FROM Fact_Region_Sales").fetchone()
        assert regional[0] == fact[0] * 4
        print(f"Fact: {fact}; regional: {regional}")
        for query in (ROOT / "sql/analytical_queries.sql").read_text().strip().split(";"):
            if query.strip():
                result = db.execute(query)
                print("\n", " | ".join(col[0] for col in result.description))
                for row in result.fetchmany(12):
                    print(" | ".join(str(value) for value in row))


if __name__ == "__main__":
    main()
