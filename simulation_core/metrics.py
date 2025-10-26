# metrics.py
import pandas as pd
import statistics as st
import os

def summarize(stats, animals, save_csv=True):
    """
    🧾 สรุปผลการจำลอง (Simulation Summary)
    Parameters:
        stats : Stats object จาก processes.py
        animals : list[Animal] จาก entities.py
        save_csv : bool -> ถ้า True จะบันทึกผลลัพธ์เป็นไฟล์
    Returns:
        summary_dict : dict สรุปผลรวมของลูกค้า
        df_animals : DataFrame ข้อมูลสัตว์แต่ละตัว
    """

    # ---------------------------
    # 1️⃣ สรุปข้อมูลลูกค้าทั้งหมด
    # ---------------------------
    total = stats.total
    served = stats.served
    lost = stats.lost
    wait_mean = round(st.mean(stats.wait), 2) if stats.wait else 0
    service_mean = round(st.mean(stats.service), 2) if stats.service else 0

    summary_dict = {
        "ลูกค้าทั้งหมด": total,
        "ให้บริการสำเร็จ": served,
        "ออกก่อนถึงคิว": lost,
        "เวลาเฉลี่ยในการรอ (นาที)": wait_mean,
        "เวลาเฉลี่ยในการให้บริการ (นาที)": service_mean,
        "อัตราการให้บริการสำเร็จ (%)": round((served / total) * 100, 2) if total else 0,
        "อัตราการออก (%)": round((lost / total) * 100, 2) if total else 0,
    }

    # ---------------------------
    # 2️⃣ สรุปข้อมูลสัตว์แต่ละตัว
    # ---------------------------
    animal_summary = []
    for a in animals:
        animal_summary.append({
            "ชื่อสัตว์": a.name,
            "ประเภท": a.species,
            "เวลาทำงานรวม (นาที)": round(a.total_active, 2),
            "เวลาพักรวม (นาที)": round(a.total_rest, 2),
            "จำนวนรอบบริการ": a.sessions,
            "Fatigue Index": round(a.fatigue_index, 2),
            "เวลาพักพื้นฐาน (นาที)": a.rest_base,
            "เวลาทำความสะอาด (นาที)": a.clean_time,
        })

    df_animals = pd.DataFrame(animal_summary)

    # ---------------------------
    # 3️⃣ (ทางเลือก) บันทึกเป็น CSV
    # ---------------------------
    if save_csv:
        os.makedirs("outputs", exist_ok=True)
        df_animals.to_csv("outputs/animal_summary.csv", index=False, encoding="utf-8-sig")
        pd.DataFrame([summary_dict]).to_csv("outputs/summary_overview.csv", index=False, encoding="utf-8-sig")
        print("✅ บันทึกไฟล์ผลลัพธ์ในโฟลเดอร์ outputs/:")
        print("   - animal_summary.csv (ข้อมูลสัตว์)")
        print("   - summary_overview.csv (ภาพรวมลูกค้า)\n")

    # ---------------------------
    # 4️⃣ คืนค่าผลลัพธ์
    # ---------------------------
    return summary_dict, df_animals
