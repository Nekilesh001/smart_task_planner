# app/app.py (top lines)
import sys
from pathlib import Path
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
import datetime
from pathlib import Path
import pandas as pd

from agents.task_parser import parse_tasks
from agents.scheduler import generate_schedule
from agents.memory_agent import load_memory, update_preferences, add_history
from agents.feedback_agent import apply_feedback

BASE = Path(__file__).resolve().parents[1]

# Load custom CSS
def load_css(path):
    with open(path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css(BASE / "app" / "styles.css")

# App Layout
st.set_page_config(page_title="Smart Task Planner", layout="wide")

# Header
col1, col2 = st.columns([4, 1])
with col1:
    st.markdown("<h1>Smart Task Planner</h1>", unsafe_allow_html=True)
with col2:
    # header image: prefer PNG (export from Figma) but fallback to SVG placeholder if PNG missing
    png_path = BASE / "app" / "static" / "ai_orb.png"
    svg_path = BASE / "app" / "static" / "ai_orb.svg"

    if png_path.exists():
        st.image(str(png_path), width=90)
    elif svg_path.exists():
        # Streamlit can show SVG content via markdown with an <img> tag
        svg_text = svg_path.read_text(encoding="utf-8")
        st.markdown(f"<div style='width:90px;height:90px'>{svg_text}</div>", unsafe_allow_html=True)
    else:
        st.write("")  # nothing to show



st.write("---")

###############################
# LEFT PANEL – Task Input
###############################
left, right = st.columns([2, 3])

with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.markdown("<div class='card-title'>Today's Tasks</div>", unsafe_allow_html=True)

    default_text = """Finish project report due 2025-12-05
Reply to client emails (urgent)
Team meeting to discuss milestones
Read paper on AI agents
Grocery shopping
Prepare slides for presentation 2025-12-02"""

    task_input = st.text_area("Enter tasks:", value=default_text, height=200)

    if st.button("Parse Tasks"):
        parsed = parse_tasks(task_input)
        st.session_state["parsed"] = parsed
        st.success("Tasks parsed successfully!")

    if "parsed" in st.session_state:
        st.write("Parsed Tasks:")
        st.json(st.session_state["parsed"])

    st.markdown("</div>", unsafe_allow_html=True)

###############################
# RIGHT PANEL – Schedule Output
###############################

with right:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.markdown("<div class='card-title'>Schedule</div>", unsafe_allow_html=True)

    prefs = load_memory().get("prefs", {"start_time": "09:00", "workday_minutes": 480})

    start_time = st.time_input("Workday Start Time", value=datetime.time.fromisoformat(prefs["start_time"]))
    work_minutes = st.slider("Work Minutes Available", 240, 720, prefs["workday_minutes"])

    if st.button("Generate Schedule"):
        tasks = st.session_state.get("parsed", parse_tasks(task_input))
        schedule = generate_schedule(
            tasks,
            start_time=start_time.strftime("%H:%M"),
            day_minutes=work_minutes
        )
        st.session_state["schedule"] = schedule
        add_history({
            "timestamp": datetime.datetime.now().isoformat(),
            "tasks": len(tasks),
            "scheduled": len(schedule["schedule"])
        })
        st.success("Schedule generated!")

    # Display schedule
    if "schedule" in st.session_state:
        sched = st.session_state["schedule"]["schedule"]

        if sched:
            st.write("### Scheduled Tasks")

            df = pd.DataFrame(sched)
            st.dataframe(df)

        if st.session_state["schedule"]["remaining"]:
            st.warning("Remaining Tasks:")
            st.json(st.session_state["schedule"]["remaining"])

    st.markdown("</div>", unsafe_allow_html=True)

###############################
# Preferences (Sidebar)
###############################

with st.sidebar:
    st.header("Preferences")

    new_start = st.time_input("Preferred Start Time", value=datetime.time.fromisoformat(prefs["start_time"]))
    new_minutes = st.number_input("Preferred Work Minutes", value=prefs["workday_minutes"])

    if st.button("Save Preferences"):
        update_preferences({
            "start_time": new_start.strftime("%H:%M"),
            "workday_minutes": int(new_minutes)
        })
        st.success("Preferences saved!")

    st.write("### History Log")
    st.json(load_memory().get("history", []))
