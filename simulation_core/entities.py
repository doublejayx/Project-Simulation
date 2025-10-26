# entities.py
import math, random
from dataclasses import dataclass, field
import pandas as pd

@dataclass
class Animal:
    name: str
    species: str
    rest_base: int
    clean_time: int = 0                     # 🧼 เวลาทำความสะอาดเฉลี่ย (นาที)
    total_active: float = 0
    total_rest: float = 0
    sessions: int = 0
    consecutive: int = 0
    next_available_time: float = 0.0
    bookings: list = field(default_factory=list)

    def start_service(self):
        self.consecutive += 1

    def add_active(self, t: float):
        self.total_active += t

    def rest(self, minutes: float):
        self.total_rest += minutes
        self.sessions += 1
        self.consecutive = 0
        self.next_available_time += minutes

    def add_booking(self, start_time: float, end_time: float):
        self.bookings.append((start_time, end_time))
        self.next_available_time = end_time + self.rest_base

    @property
    def fatigue_index(self):
        total = self.total_active + self.total_rest
        return (self.total_active / total) if total > 0 else 0.0


# ============================================================
# 🧠 ฟังก์ชันสร้างสัตว์ทั้งหมด พร้อมเวลาทำความสะอาด
# ============================================================
def create_animals():
    rest_ranges = {
        "แมว": (10, 20),
        "สุนัข": (10, 25),
        "แพะ": (20, 30),
        "เป็ด": (15, 25),
        "ห่าน": (20, 30),
        "กระต่าย": (25, 35),
        "กระรอก": (25, 35),
        "ชินชิล่า": (30, 40),
        "เฟนเนค ฟ็อกซ์": (35, 45),
        "แพรรี่ด็อก": (30, 40),
        "เม่นแคระ": (40, 50),
        "งู": (40, 60),
    }

    cleaning_time = {
        "แมว": 10,
        "สุนัข": 15,
        "แพะ": 15,
        "เป็ด": 10,
        "ห่าน": 15,
        "กระต่าย": 10,
        "กระรอก": 10,
        "ชินชิล่า": 20,
        "เฟนเนค ฟ็อกซ์": 25,
        "แพรรี่ด็อก": 15,
        "เม่นแคระ": 20,
        "งู": 25,
    }

    animal_counts = {
        # Pet
        "แมว": 10,
        "สุนัข": 7,
        "แพะ": 4,
        "เป็ด": 2,
        "ห่าน": 2,
        # Exotic
        "กระต่าย": 15,
        "กระรอก": 8,
        "ชินชิล่า": 4,
        "เฟนเนค ฟ็อกซ์": 4,
        "แพรรี่ด็อก": 6,
        "เม่นแคระ": 4,
        "งู": 3,
    }

    animals = []
    for name, count in animal_counts.items():
        species = "Pet" if name in ["แมว", "สุนัข", "แพะ", "เป็ด", "ห่าน"] else "Exotic"
        rest_min, rest_max = rest_ranges[name]
        clean = cleaning_time.get(name, 10)
        for i in range(count):
            rest_time = random.randint(rest_min, rest_max)
            animals.append(Animal(f"{name}{i+1}", species, rest_time, clean))
    return animals


# ============================================================
# 🧾 สรุปเวลาพัก + ทำความสะอาดต่อชนิดสัตว์
# ============================================================
def summarize_rest_cleaning(animals):
    """สรุปเวลาพักเฉลี่ย, เวลาทำความสะอาด, และรวมเวลาทั้งหมดต่อชนิด"""
    summary = {}
    for a in animals:
        key = a.name.rstrip("0123456789")
        if key not in summary:
            summary[key] = {"rests": [], "clean": a.clean_time}
        summary[key]["rests"].append(a.rest_base)

    rows = []
    for species, info in summary.items():
        avg_rest = round(sum(info["rests"]) / len(info["rests"]), 2)
        clean = info["clean"]
        total = avg_rest + clean
        rows.append({
            "ชนิดสัตว์": species,
            "เวลาพักเฉลี่ย (นาที)": avg_rest,
            "เวลาทำความสะอาด (นาที)": clean,
            "รวมเวลาพัก+ทำความสะอาด (นาที)": total
        })

    df = pd.DataFrame(rows).sort_values("รวมเวลาพัก+ทำความสะอาด (นาที)")
    df.to_csv("rest_cleaning_summary.csv", index=False)
    print(df)
    print("\n✅ บันทึกไฟล์แล้ว: rest_cleaning_summary.csv")
    return df
