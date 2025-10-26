# run.py
from config import SimConfig
from processes import run_simulation
from metrics import summarize
from entities import summarize_rest_cleaning

# -------------------------------
# 1️⃣ ตั้งค่าเริ่มต้น
# -------------------------------
cfg = SimConfig()

# -------------------------------
# 2️⃣ รันจำลอง 1 วัน
# -------------------------------
stats, animals = run_simulation(cfg)

# -------------------------------
# 3️⃣ สรุปผลจำลอง + บันทึกเป็น CSV
# -------------------------------
summary, df_animals = summarize(stats, animals, save_csv=True)

# -------------------------------
# 4️⃣ สรุปเวลาพักเฉลี่ย + ทำความสะอาดต่อชนิดสัตว์
# -------------------------------
summarize_rest_cleaning(animals)

# -------------------------------
# 5️⃣ แสดงผลรวมใน Terminal
# -------------------------------
print("\n📊 สรุปผลจำลอง:")
for k, v in summary.items():
    print(f"{k}: {v}")

print("\n✅ สรุปผลสัตว์ทั้งหมดถูกบันทึกไว้ในโฟลเดอร์ outputs/")