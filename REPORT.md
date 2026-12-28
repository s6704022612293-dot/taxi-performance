# รายงานประสิทธิภาพคิวรี

ข้อมูลจำลอง 1,000,000 เที่ยว (ไม่ใช่ข้อมูลจริง)

## ความเร็ว (ค่าที่ดีที่สุดจาก 5 รอบ)

| | เวลา (ms) | query plan |
|---|---|---|
| ก่อนทำ index | 126.38 | SCAN trips; USE TEMP B-TREE FOR GROUP BY |
| หลังทำ index | 0.97 | SEARCH trips USING COVERING INDEX idx_pickup (pickup>? AND pickup<?); USE TEMP B-TREE FOR GROUP BY |

## เที่ยวในวันที่ 2025-06-01

| โซน | จำนวนเที่ยว | ค่าโดยสารเฉลี่ย |
|---|---|---|
| Airport | 523 | 24.08 |
| Downtown | 534 | 24.01 |
| Midtown | 568 | 24.85 |
| Suburb | 538 | 24.65 |
| Uptown | 562 | 24.19 |
