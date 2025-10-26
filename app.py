import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import timedelta

# --- Page Configuration (จากไฟล์ 2) ---
st.set_page_config(
    page_title="🐾 Pet & Exotic Café – Simulation + Booking",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Header (จากไฟล์ 2) ---
st.markdown(
    """
    <div style="background-color: #F7F2C3; padding: 20px; border-radius: 10px; margin-bottom: 20px;">
        <div style="text-align: center;">
            <div style="background-color: #FFFFFF; padding: 10px 20px; border-radius: 25px; display: inline-block; box-shadow: 0 4px 8px rgba(0,0,0,0.1); margin-bottom: 15px;">
                <h1 style="color: #CD2D2D; text-shadow: 2px 2px 4px rgba(0,0,0,0.2); margin: 0; front-size: 2.5em">🐾 Pet & Exotic Café Booking System 🐾</h1>
            </div>
            <div>
                <p style="color: #4A4A4A; font-size: 1.1em; margin: 0;">✨ ระบบจองรอบ + จำลองเวลาพักของสัตว์จริงจาก Simulation ✨</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()


# --- โหลดข้อมูลเวลาพัก+ทำความสะอาดจาก Simulation (คงไว้จากไฟล์ 1) ---
# *** อัปเดต: เปลี่ยน path ให้อ่านจาก simulation_core/ ตามโค้ดใหม่ ***
@st.cache_data
def load_rest_cleaning():
    FILE_PATH = "simulation_core/rest_cleaning_summary.csv"
    try:
        df = pd.read_csv(FILE_PATH)
        st.success(f"✅ โหลดข้อมูล Simulation สำเร็จ (จาก {FILE_PATH})")
    except:
        st.warning(f"⚠️ ยังไม่มีไฟล์ {FILE_PATH} — โปรดรัน Simulation ก่อน")
        df = pd.DataFrame(columns=["ชนิดสัตว์", "เวลาพักเฉลี่ย (นาที)", "เวลาทำความสะอาด (นาที)", "รวมเวลาพัก+ทำความสะอาด (นาที)"])
    return df

df_rest = load_rest_cleaning()

# --- Map species → rest/clean time (คงไว้จากไฟล์ 1) ---
def get_rest_clean_time(species):
    if df_rest.empty:
        return 15, 10  # default
    row = df_rest[df_rest["ชนิดสัตว์"] == species]
    if not row.empty:
        return int(row["เวลาพักเฉลี่ย (นาที)"].iloc[0]), int(row["เวลาทำความสะอาด (นาที)"].iloc[0])
    
    # ถ้าชนิดสัตว์ใหม่ (เช่น กระต่าย, งู) ไม่มีใน CSV ให้ใช้ default
    if species == "กระต่าย":
        return 15, 10
    if species == "งู":
        return 10, 10
        
    return 15, 10  # default ทั่วไป

# --- Room Configuration (ผสมผสาน 2 ไฟล์) ---
# ดึงค่าจาก simulation (ตรรกะจากไฟล์ 1)
REST_CAT, CLEAN_CAT = get_rest_clean_time("แมว")
REST_DOG, CLEAN_DOG = get_rest_clean_time("สุนัข")
# ตรรกะพิเศษสำหรับ 'สัตว์พิเศษ' จากไฟล์ 1
REST_EXOTIC, CLEAN_EXOTIC = (int(df_rest["เวลาพักเฉลี่ย (นาที)"].mean()), int(df_rest["เวลาทำความสะอาด (นาที)"].mean())) if not df_rest.empty else (25, 20)
# ดึงค่าสำหรับห้องใหม่ (จากไฟล์ 2) โดยใช้ default จาก get_rest_clean_time
REST_RABBIT, CLEAN_RABBIT = get_rest_clean_time("กระต่าย")
REST_SNAKE, CLEAN_SNAKE = get_rest_clean_time("งู")

# ใช้โครงสร้างห้องจากไฟล์ 2 แต่แทนที่ค่า rest/clean ด้วยค่า dynamic จากไฟล์ 1
ROOMS = {
    "ห้องน้องแมว 🐱": {"capacity": 5, "icon": "🐱", "service_time": 90, "rest_time": REST_CAT, "clean_time": CLEAN_CAT},
    "ห้องน้องหมา 🐶": {"capacity": 3, "icon": "🐶", "service_time": 90, "rest_time": REST_DOG, "clean_time": CLEAN_DOG},
    "ห้องน้องกระต่าย 🐰": {"capacity": 7, "icon": "🐰", "service_time": 60, "rest_time": REST_RABBIT, "clean_time": CLEAN_RABBIT},
    "ห้องน้องงู 🐍": {"capacity": 3, "icon": "🐍", "service_time": 60, "rest_time": REST_SNAKE, "clean_time": CLEAN_SNAKE},
    "โซนด้านนอก 🌳": {"capacity": 10, "icon": "🌳", "service_time": 90, "rest_time": 0, "clean_time": 20}, # ค่าเฉพาะจากไฟล์ 2
    "ห้องสัตว์พิเศษ 🐾": {"capacity": 15, "icon": "🐾", "service_time": 90, "rest_time": REST_EXOTIC, "clean_time": CLEAN_EXOTIC},
}

WORK_START = 9 * 60  # Cafe opens at 09:00
WORK_END = 18 * 60   # Cafe closes at 18:00

# --- Helper Functions (อัปเกรด to_clock จากไฟล์ 2) ---
def to_clock(minutes_from_start):
    """Converts minutes from opening time to a HH:MM string."""
    start_time = timedelta(minutes=WORK_START)
    current_time = start_time + timedelta(minutes=minutes_from_start)
    hours, remainder = divmod(current_time.seconds, 3600)
    minutes, _ = divmod(remainder, 60)
    return f"{int(hours):02d}:{int(minutes):02d}"

@st.cache_data
def generate_room_schedule(): # เปลี่ยนชื่อฟังก์ชันให้เหมือนไฟล์ 2
    """Generates a DataFrame with all possible booking rounds for all rooms."""
    schedule_rows = []
    total_minutes_in_day = WORK_END - WORK_START
    for room, info in ROOMS.items():
        current_minute = 0
        round_num = 1
        service_time = info["service_time"]
        total_break_time = info["rest_time"] + info["clean_time"]
        
        while current_minute + service_time <= total_minutes_in_day:
            start_minute = current_minute
            end_minute = current_minute + service_time
            start_clock = to_clock(start_minute)
            end_clock = to_clock(end_minute)
            
            # ใช้ format slot_id และโครงสร้างข้อมูลจากไฟล์ 2
            schedule_rows.append({
                "room": room, "round": round_num,
                "slot_id": f"รอบที่ {round_num} ({start_clock} – {end_clock})",
                "start_time": start_clock, "end_time": end_clock,
                "service": service_time, "rest": info["rest_time"], "clean": info["clean_time"],
            })
            current_minute += service_time + total_break_time
            round_num += 1
    return pd.DataFrame(schedule_rows)

schedule = generate_room_schedule()

# --- Session State Initialization (ใช้ชื่อตัวแปรจากไฟล์ 2) ---
if "room_bookings" not in st.session_state:
    st.session_state["room_bookings"] = []

def count_people_in_slot(room, slot_id): # เปลี่ยนชื่อฟังก์ชันให้เหมือนไฟล์ 2
    """Calculates total people booked for a specific room and slot ID."""
    return sum(b["people"] for b in st.session_state.room_bookings if b["room"] == room and b["slot"] == slot_id)

# --- Sidebar (โครงสร้างจากไฟล์ 2) ---
with st.sidebar:
    # st.image("photo/dog.jpg", width=500) # หากมีไฟล์รูปภาพ ให้ uncomment
    st.title("เมนูหลัก")
    # เพิ่มการเลือกหน้า (จากไฟล์ 2) และเพิ่มหน้า Simulation (จากไฟล์ 1)
    page = st.selectbox("เลือกหน้า", ["ระบบจองห้อง (Booking)", "แดชบอร์ด (Dashboard)", "ข้อมูล Simulation"])
    st.divider()
    
    st.header("🗓️ จองคิวห้องใหม่")
    name = st.text_input("ชื่อผู้จอง*", placeholder="เช่น สมชาย ใจดี")
    room = st.selectbox("เลือกห้อง", list(ROOMS.keys()))
    
    room_slots = schedule[schedule["room"] == room]["slot_id"].tolist()
    slot_id = st.selectbox("เลือกรอบเวลา", room_slots)
    
    capacity = ROOMS[room]["capacity"]
    people = st.number_input(f"จำนวนคน (สูงสุด {capacity} คน)", min_value=1, max_value=capacity, step=1)

    booked_count = count_people_in_slot(room, slot_id)
    remaining_spots = capacity - booked_count
    
    if remaining_spots > 0:
        st.info(f"✅ ว่าง {remaining_spots} ที่")
    else:
        st.warning("❌ รอบเวลานี้เต็มแล้ว")

    if st.button("📅 ยืนยันการจอง", use_container_width=True, type="primary"):
        if not name:
            st.error("⚠️ กรุณากรอกชื่อผู้จองก่อน")
        elif remaining_spots < people:
            st.error(f"❌ ที่นั่งไม่พอ! เหลือเพียง {remaining_spots} ที่เท่านั้น")
        else:
            # อัปเดต state ให้ตรงกับชื่อใหม่ (room_bookings)
            st.session_state.room_bookings.append({
                "name": name, "room": room, "slot": slot_id, "people": people
            })
            st.success(f"✅ จองสำเร็จ! ({name}, {people} คน)")
            st.balloons()
            
    st.divider()
    if st.button("🧹 ล้างข้อมูลทั้งหมด", use_container_width=True):
        st.session_state["room_bookings"] = []
        st.rerun()

# --- Main Page Content (ใช้โครงสร้าง if/elif จากไฟล์ 2) ---

if page == "ระบบจองห้อง (Booking)":
    # ใช้ UI การแสดงผลแบบ tab-per-room จากไฟล์ 2
    st.subheader("🏠 สถานะรอบห้องแต่ละประเภท")
    tab_names = [f"{ROOMS[r]['icon']} {r.split(' ')[0]}" for r in ROOMS.keys()]
    tabs = st.tabs(tab_names)
    
    for i, room_name in enumerate(ROOMS.keys()):
        with tabs[i]:
            cap = ROOMS[room_name]["capacity"]
            st.markdown(f"**{room_name}** | **ความจุสูงสุด:** {cap} คนต่อรอบ | **รอบบริการ:** {ROOMS[room_name]['service_time']} นาที")
            room_df = schedule[schedule["room"] == room_name]
            
            # จัดเรียงคอลัมน์
            num_cols = 4 # เหมือนไฟล์ 1
            cols = st.columns(num_cols)
            for j, s in enumerate(room_df.itertuples()):
                booked = count_people_in_slot(room_name, s.slot_id)
                with cols[j % num_cols].container(border=True):
                    icon = "✅" if booked < cap else "❌"
                    st.metric(
                        label=f"{icon} {s.slot_id}",
                        value=f"{booked}/{cap} คน",
                        delta=f"ว่าง {cap - booked} ที่" if booked < cap else "เต็ม",
                        delta_color="normal" if booked < cap else "inverse",
                    )
                    
    st.divider()
    st.subheader("🧾 รายการจองทั้งหมด") # เปลี่ยนเป็น "ทั้งหมด"
    if not st.session_state.room_bookings:
        st.info("ยังไม่มีการจองในระบบ...")
    else:
        # ใช้ชื่อตัวแปร booking_df จากไฟล์ 2
        booking_df = pd.DataFrame(st.session_state.room_bookings).rename(columns={"room": "ห้อง", "slot": "รอบเวลา", "name": "ชื่อผู้จอง", "people": "จำนวนคน"})
        st.dataframe(booking_df, use_container_width=True, hide_index=True)


elif page == "แดชบอร์ด (Dashboard)":
    # ใช้ Layout metric 4-column จากไฟล์ 2
    st.subheader("📊 สรุปภาพรวมประจำวัน")
    col1, col2, col3, col4 = st.columns(4)
    total_bookings = len(st.session_state.room_bookings)
    total_people = sum(b["people"] for b in st.session_state.room_bookings)
    total_rooms = len(ROOMS)
    avg_people = total_people / total_bookings if total_bookings > 0 else 0
    col1.metric("จำนวนห้องทั้งหมด", total_rooms)
    col2.metric("การจองทั้งหมด", f"{total_bookings} ครั้ง")
    col3.metric("จำนวนลูกค้าทั้งหมด", f"{total_people} คน")
    col4.metric("เฉลี่ยต่อการจอง", f"{avg_people:.1f} คน")

    st.divider()
    st.subheader("🌡️ Heatmap ความหนาแน่นของการจอง")
    if total_bookings > 0:
        heat_df = pd.DataFrame(st.session_state.room_bookings)
        # ใช้ logic pivot/imshow ที่เหมือนกัน (แค่เปลี่ยนชื่อตัวแปร)
        heat_pivot = heat_df.pivot_table(index="room", columns="slot", values="people", aggfunc=np.sum, fill_value=0)
        fig = px.imshow(heat_pivot, text_auto=True, color_continuous_scale="YlOrRd", aspect="auto", # ใช้สีจากไฟล์ 1
                        labels=dict(x="รอบเวลา", y="ห้อง", color="จำนวนคน"))
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("ยังไม่มีข้อมูลการจองเพียงพอสำหรับสร้าง Heatmap")

# หน้าใหม่ที่ดึงมาจาก Tab 3 ของไฟล์ 1
elif page == "ข้อมูล Simulation":
    st.subheader("🧼 ข้อมูลเวลาพัก + ทำความสะอาดจาก Simulation")

    # --- 🔁 ส่วนที่เพิ่มเข้ามาตามคำขอ ---
    st.markdown("### 🔁 จำลองระบบใหม่ (Run Simulation Again)")
    st.caption("คลิกปุ่มนี้เพื่อรัน Simulation ใหม่และอัปเดตข้อมูลเวลาพัก/ทำความสะอาด (ต้องมีโฟลเดอร์ `simulation_core`)")
    if st.button("🔁 รัน Simulation ใหม่", use_container_width=True, type="primary"):
        try:
            with st.spinner("กำลังจำลองระบบใหม่... โปรดรอสักครู่ 🐾"):
                # Import ภายใน button เพื่อไม่ให้แอปหลักช้า
                from simulation_core.config import SimConfig
                from simulation_core.processes import run_simulation
                from simulation_core.entities import summarize_rest_cleaning

                cfg = SimConfig()
                stats, animals = run_simulation(cfg)
                summarize_rest_cleaning(animals)  # ฟังก์ชันนี้จะบันทึกไฟล์ใน simulation_core/

            st.success("✅ จำลองเสร็จสิ้น! ข้อมูลใหม่ถูกบันทึกแล้ว (simulation_core/rest_cleaning_summary.csv)")
            st.balloons()
            # เคลียร์ cache และ rerun แอปเพื่อให้ load_rest_cleaning() ดึงข้อมูลใหม่
            st.cache_data.clear()
            st.rerun()
        except ImportError:
            st.error("❌ ไม่พบโมดูล 'simulation_core' โปรดตรวจสอบว่าไฟล์ simulation อยู่ในตำแหน่งที่ถูกต้อง")
        except Exception as e:
            st.error(f"❌ เกิดข้อผิดพลาด أثناء รัน Simulation: {e}")
            
    st.divider()
    # --- จบส่วนที่เพิ่มเข้ามา ---


    if df_rest.empty:
        st.warning("ยังไม่มีข้อมูลจำลอง โปรดคลิกปุ่ม 'รัน Simulation ใหม่' ด้านบน")
    else:
        # --- ส่วนเดิม (แสดงผล) ---
        st.dataframe(df_rest, use_container_width=True, hide_index=True)
        fig = px.bar(df_rest, x="ชนิดสัตว์", y="รวมเวลาพัก+ทำความสะอาด (นาที)",
                     color="ชนิดสัตว์", text_auto=True,
                     title="เวลาพักรวมต่อชนิดสัตว์ (นาที)")
        st.plotly_chart(fig, use_container_width=True)

        # --- 🧮 ส่วนคำนวณรอบ (จากคำขอก่อนหน้า) ---
        st.divider()
        st.subheader("📅 คำนวณจำนวนรอบเปิดให้บริการต่อวัน (จากข้อมูลจำลองจริง)")
        st.caption("ส่วนนี้เป็นการคำนวณจำลอง โดยสมมติให้ 'เวลาบริการ' = 90 นาที สำหรับทุกประเภทสัตว์ เพื่อเปรียบเทียบผลกระทบของ 'เวลาพัก'")

        OPEN_MINUTES = WORK_END - WORK_START  # 540 นาที (9 ชม.)

        df_rounds = df_rest.copy()
        df_rounds["เวลาบริการ (นาที)"] = 90  # สมมติเวลาบริการ 90 นาที เพื่อเปรียบเทียบ
        df_rounds["เวลารวมต่อรอบ (นาที)"] = (
            df_rounds["เวลาพักเฉลี่ย (นาที)"] +
            df_rounds["เวลาทำความสะอาด (นาที)"] +
            df_rounds["เวลาบริการ (นาที)"]
        )
        df_rounds["รอบต่อวัน (ครั้ง)"] = (OPEN_MINUTES // df_rounds["เวลารวมต่อรอบ (นาที)"]).astype(int)

        st.dataframe(
            df_rounds[["ชนิดสัตว์", "เวลาบริการ (นาที)", "เวลาพักเฉลี่ย (นาที)",
                       "เวลาทำความสะอาด (นาที)", "เวลารวมต่อรอบ (นาที)", "รอบต่อวัน (ครั้ง)"]],
            hide_index=True,
            use_container_width=True
        )

        fig_rounds = px.bar(
            df_rounds, x="ชนิดสัตว์", y="รอบต่อวัน (ครั้ง)",
            color="ชนิดสัตว์", text_auto=True,
            title="จำนวนรอบเปิดให้บริการต่อวัน (หากสมมติว่าบริการ 90 นาทีเท่ากัน)"
        )
        st.plotly_chart(fig_rounds, use_container_width=True)