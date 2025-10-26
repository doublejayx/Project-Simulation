# reservation.py
from entities import Animal
from config import SimConfig
import math

def make_reservations(animals: list[Animal], cfg: SimConfig):
    """จัดรอบจองคิวตามเวลาพักของสัตว์แต่ละชนิด"""
    start = 0
    end = cfg.SIM_TIME_MIN
    slot_length = cfg.SERVICE_MEAN + 15  # รอบละ เวลาบริการ + cleaning

    schedule = []

    # วนรอบทีละ slot
    current = start
    while current < end:
        for a in animals:
            # ถ้าสัตว์ตัวนี้พร้อมใช้งาน
            if a.next_available_time <= current:
                service_start = current
                service_end = current + cfg.SERVICE_MEAN
                a.add_booking(service_start, service_end)
                schedule.append({
                    "animal": a.name,
                    "species": a.species,
                    "start": service_start,
                    "end": service_end
                })
                # บวกเวลาพักของสัตว์ชนิดนั้น
                a.next_available_time = service_end + a.rest_base
        current += slot_length

    return schedule
