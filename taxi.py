"""ข้อมูลแท็กซี่จำลอง -> SQLite -> วัดความเร็วก่อน/หลังทำ index -> REPORT.md"""
import random
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

ROWS = 1_000_000
ZONES = ["Airport", "Downtown", "Midtown", "Uptown", "Suburb"]
QUERY = """SELECT zone, COUNT(*), AVG(fare) FROM trips
WHERE pickup >= '2025-06-01' AND pickup < '2025-06-02' GROUP BY zone"""


def make_trips(n, seed=42):
    rng = random.Random(seed)
    start = datetime(2025, 1, 1)
    for _ in range(n):
        pickup = start + timedelta(seconds=rng.randrange(365 * 86400))
        km = round(rng.uniform(0.5, 25), 2)
        yield str(pickup), rng.choice(ZONES), km, round(2.5 + km * 1.6 + rng.uniform(0, 3), 2)


def load(db, rows):
    db.execute("DROP TABLE IF EXISTS trips")
    db.execute("CREATE TABLE trips (pickup TEXT, zone TEXT, km REAL, fare REAL)")
    db.executemany("INSERT INTO trips VALUES (?, ?, ?, ?)", rows)
    db.commit()


def measure(db, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        result = db.execute(QUERY).fetchall()
        best = min(best, time.perf_counter() - start)
    plan = db.execute("EXPLAIN QUERY PLAN " + QUERY).fetchall()
    return result, best * 1000, "; ".join(row[-1] for row in plan)


def run(n=ROWS, db_path="taxi.db", report_path="REPORT.md"):
    db = sqlite3.connect(db_path)
    load(db, make_trips(n))
    before, before_ms, before_plan = measure(db)
    db.execute("CREATE INDEX idx_pickup ON trips (pickup, zone, fare)")
    after, after_ms, after_plan = measure(db)
    assert [r[:2] for r in before] == [r[:2] for r in after], "ผลลัพธ์ไม่ตรงกัน"

    lines = ["# รายงานประสิทธิภาพคิวรี", "",
             f"ข้อมูลจำลอง {n:,} เที่ยว (ไม่ใช่ข้อมูลจริง)", "",
             "## ความเร็ว (ค่าที่ดีที่สุดจาก 5 รอบ)", "",
             "| | เวลา (ms) | query plan |", "|---|---|---|",
             f"| ก่อนทำ index | {before_ms:.2f} | {before_plan} |",
             f"| หลังทำ index | {after_ms:.2f} | {after_plan} |", "",
             "## เที่ยวในวันที่ 2025-06-01", "",
             "| โซน | จำนวนเที่ยว | ค่าโดยสารเฉลี่ย |", "|---|---|---|"]
    lines += [f"| {zone} | {count:,} | {fare:.2f} |" for zone, count, fare in after]
    Path(report_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    db.close()
    return before_ms, after_ms


if __name__ == "__main__":
    print("กำลังสร้างข้อมูล รอสักครู่...")
    before, after = run()
    print(f"ก่อน {before:.2f} ms | หลัง {after:.2f} ms | ดู REPORT.md")
