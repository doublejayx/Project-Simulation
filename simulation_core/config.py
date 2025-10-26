from dataclasses import dataclass

@dataclass
class SimConfig:
    SIM_TIME_MIN: int = 8 * 60         # 8 ชั่วโมง = 480 นาที
    MEAN_INTERARRIVAL: float = 8       # ลูกค้าเข้ามาเฉลี่ยทุก 8 นาที
    SERVICE_MEAN: float = 90           # เวลาบริการเฉลี่ย 90 นาที
    SERVICE_SD: float = 15
    PATIENCE_LIMIT: float = 30         # ถ้ารอเกิน 30 นาที = ออก
    MAX_CONSECUTIVE: int = 3           # ใช้งานติดกันกี่รอบก่อนพักเพิ่ม
    EXTRA_REST: float = 15             # เวลาพักเพิ่ม (ถ้าเกิน limit)
    SEED: int = 42
