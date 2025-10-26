# processes.py
import math
import random, simpy
from entities import Animal, create_animals
from config import SimConfig
from typing import Callable

# ------------------------
# 🕒 แปลงเวลาให้อ่านง่าย
# ------------------------
def clock_time(minutes: float, start_hour: int = 8) -> str:
    total = int(minutes)
    h = start_hour + total // 60
    m = total % 60
    return f"{h:02d}:{m:02d}"

# ------------------------
# 📊 ตัวเก็บสถิติ
# ------------------------
class Stats:
    def __init__(self):
        self.wait = []
        self.service = []
        self.lost = 0
        self.total = 0
        self.served = 0

# ------------------------
# 🐾 คอกสัตว์ (Resource Pool)
# ------------------------
class AnimalPool:
    def __init__(self, env: simpy.Environment, animals: list[Animal]):
        self.env = env
        self.store = simpy.Store(env, capacity=len(animals))
        for a in animals:
            self.store.put(a)

    def request(self):
        return self.store.get()

    def release_after_rest(self, animal: Animal, rest_min: float):
        """ให้สัตว์พัก และคืนเข้าคอกหลังพักครบ"""
        def _rest():
            yield self.env.timeout(rest_min)
            yield self.store.put(animal)
            print(f"🐾 {animal.name} พร้อมให้บริการอีกครั้งเวลา {clock_time(self.env.now)}")
        self.env.process(_rest())

# ------------------------
# 👤 ลูกค้าหนึ่งคน
# ------------------------
def customer(env, name, pool, stats, service_sampler: Callable[[], float], cfg: SimConfig):
    arrival = env.now
    stats.total += 1
    print(f"👣 {name} มาถึงเวลา {clock_time(arrival)}")

    req = pool.request()
    timeout = env.timeout(cfg.PATIENCE_LIMIT)
    result = yield req | timeout

    # กรณีรอนานเกิน limit
    if timeout in result:
        stats.lost += 1
        print(f"❌ {name} ออกเวลา {clock_time(env.now)} (รอนานเกิน {cfg.PATIENCE_LIMIT} นาที)")
        return

    # ได้สัตว์ให้บริการ
    animal = result[req]
    wait = env.now - arrival
    stats.wait.append(wait)
    print(f"✅ {name} ได้สัตว์ '{animal.name}' ({animal.species}) ที่เวลา {clock_time(env.now)} (รอ {wait:.1f} นาที)")

    # เริ่มบริการ
    animal.start_service()
    duration = max(1.0, service_sampler())  # ป้องกันเวลาบริการติดลบ
    animal.add_active(duration)
    stats.service.append(duration)
    yield env.timeout(duration)
    stats.served += 1
    print(f"🏁 {name} เสร็จบริการเวลา {clock_time(env.now)} (ใช้เวลา {duration:.1f} นาที)")

    # 💤 เวลาพักของสัตว์ (รวมเวลาทำความสะอาด)
    rest_min = animal.rest_base + animal.clean_time
    if animal.consecutive >= cfg.MAX_CONSECUTIVE:
        rest_min += cfg.EXTRA_REST  # พักเพิ่มถ้าเหนื่อยเกิน
        print(f"💤 {animal.name} ทำงานติดกัน {animal.consecutive} รอบ → พักเพิ่ม {cfg.EXTRA_REST} นาที")

    animal.rest(rest_min)
    pool.release_after_rest(animal, rest_min)
    print(f"😴 {animal.name} เริ่มพัก {rest_min:.1f} นาที (รวมทำความสะอาด) ถึง {clock_time(env.now + rest_min)}")

# ------------------------
# 🚶‍♀️ การมาของลูกค้า
# ------------------------
def arrivals(env, pool, stats, cfg, service_sampler):
    i = 0
    while True:
        yield env.timeout(random.expovariate(1.0 / cfg.MEAN_INTERARRIVAL))
        i += 1
        env.process(customer(env, f"ลูกค้า{i}", pool, stats, service_sampler, cfg))

# ------------------------
# ⏱️ สุ่มเวลาบริการ (Lognormal Distribution)
# ------------------------
def service_sampler(cfg):
    mean, sd = cfg.SERVICE_MEAN, cfg.SERVICE_SD
    mu = math.log(mean) - 0.5 * math.log(1 + (sd**2 / mean**2))
    sigma = (math.log(1 + (sd**2 / mean**2)))**0.5
    return lambda: random.lognormvariate(mu, sigma)

# ------------------------
# ▶️ ฟังก์ชันหลักสำหรับรัน Simulation
# ------------------------
def run_simulation(cfg: SimConfig):
    random.seed(cfg.SEED)
    env = simpy.Environment()
    animals = create_animals()
    pool = AnimalPool(env, animals)
    stats = Stats()

    print("🚀 เริ่มการจำลองระบบคาเฟ่สัตว์เลี้ยง...\n")
    env.process(arrivals(env, pool, stats, cfg, service_sampler(cfg)))
    env.run(until=cfg.SIM_TIME_MIN)
    print("\n✅ การจำลองเสร็จสิ้น!\n")
    return stats, animals
