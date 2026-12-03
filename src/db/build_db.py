from pathlib import Path
import duckdb

DB = Path("data/game.duckdb")
RAW = Path("data/raw")


def build():
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    for table in ("players", "sessions", "purchases"):
        path = (RAW / f"{table}.csv").as_posix()
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv_auto('{path}')")
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {n:,} rows")
    con.execute(Path("src/db/views.sql").read_text())
    con.close()
    print("Built", DB)


if __name__ == "__main__":
    build()