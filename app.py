from __future__ import annotations
import io
from pathlib import Path
from datetime import date
from typing import List

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

# =========================
# App Config & Theme
# =========================
st.set_page_config(
    page_title="Web Scripting Lab Simulator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY = "#1666C0"
MUTED = "#6B7280"

def badge(text: str, color: str = PRIMARY):
    st.markdown(
        f"<span style='background:{color}; color:white; padding:3px 8px; border-radius:12px; font-size:0.8rem;'>{text}</span>",
        unsafe_allow_html=True
    )

def hr():
    st.markdown("<hr style='border:1px solid #eaeaea;'>", unsafe_allow_html=True)

def page_title(title: str, subtitle: str = ""):
    st.markdown(f"<h2 style='margin-bottom:0'>{title}</h2>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<p style='color:{MUTED}; margin-top:4px'>{subtitle}</p>", unsafe_allow_html=True)

# =========================
# Sample Data Generators
# =========================
def sample_csv_cleaner() -> pd.DataFrame:
    df = pd.DataFrame({
        "id": np.arange(1, 21),
        "value": [10,12,15,14,13,18,21,19,17,16,15,14,25,27,26,30,29,28,22,24],
        "category": ["A","A","B","B","A","C","B","A","C","B","A","C","B","A","C","B","A","C","B","A"],
        "date": pd.date_range("2025-01-10", periods=20, freq="D").date
    })
    return df

def sample_feedback() -> pd.DataFrame:
    rows = [
        {"student_id": "S001", "instructor": "Dr. Ahmed", "clarity": 4, "pace": 4, "usefulness": 5, "comments": "Clear delivery and helpful examples."},
        {"student_id": "S002", "instructor": "Dr. Ahmed", "clarity": 5, "pace": 3, "usefulness": 4, "comments": "Great slides, pace could be slower."},
        {"student_id": "S003", "instructor": "Dr. Noor",  "clarity": 3, "pace": 4, "usefulness": 3, "comments": "More hands-on demos needed."},
        {"student_id": "S004", "instructor": "Dr. Noor",  "clarity": 4, "pace": 5, "usefulness": 4, "comments": "Good balance and engaging tasks."},
        {"student_id": "S005", "instructor": "Dr. Ahmed", "clarity": 4, "pace": 4, "usefulness": 4, "comments": "Overall solid lectures."},
        {"student_id": "S006", "instructor": "Dr. Noor",  "clarity": 5, "pace": 5, "usefulness": 5, "comments": "Excellent course organization."},
        {"student_id": "S007", "instructor": "Dr. Ahmed", "clarity": 3, "pace": 3, "usefulness": 3, "comments": "Could include more coding labs."},
        {"student_id": "S008", "instructor": "Dr. Noor",  "clarity": 4, "pace": 4, "usefulness": 5, "comments": "Loved the assignments."}
    ]
    return pd.DataFrame(rows)

def generate_placeholder_images(n: int = 8, size=(256, 256)) -> List[bytes]:
    imgs = []
    for i in range(n):
        img = Image.new("RGB", size, (30 + 25*i % 255, 120 + 15*i % 255, 180 + 20*i % 255))
        d = ImageDraw.Draw(img)
        d.text((10, 10), f"Sample {i+1}", fill=(255,255,255))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        imgs.append(buf.getvalue())
    return imgs

# Cache for image thumb
@st.cache_data
def make_thumb(content: bytes, size=(128, 128)):
    img = Image.open(io.BytesIO(content)).convert("RGB")
    img.thumbnail(size)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

# =========================
# Sidebar Navigation
# =========================
with st.sidebar:
    st.image("https://static.streamlit.io/examples/dice.jpg", caption="Practice Lab Session", width='stretch')
    st.markdown("### Course Code: COMP 20039")
    st.caption("Select a program to simulate. Click **Run Simulation** to start.")

    program = st.radio(
        "Programs",
        [
            "🏷️ Home",
            "① Login & Profile",
            "② CSV Cleaner & Visualizer",
            "③ Image Thumbnailer",
            "④ Mini Issue Tracker",
            "⑤ Course Feedback Analyzer",
        ],
        index=0,
    )
    hr()
    st.caption("Tips")
    st.caption("• Use samples if you don’t have files\n• Resize the window for wide charts")

# =========================
# Home Page (Cards)
# =========================
def home():
    page_title("Web Scripting Lab Simulator", "Select a program. Learn by simulation before live coding.")

    cols = st.columns(3)
    with cols[0]:
        st.markdown("#### ① Login & Profile")
        st.write("Forms, validation, and `session_state`.")
        badge("Beginner")
        st.button("Open →", key="btn1", width='stretch', on_click=lambda: set_program("① Login & Profile"))
    with cols[1]:
        st.markdown("#### ② CSV Cleaner & Visualizer")
        st.write("Upload, clean, filter, and plot.")
        badge("Data")
        st.button("Open →", key="btn2", width='stretch', on_click=lambda: set_program("② CSV Cleaner & Visualizer"))
    with cols[2]:
        st.markdown("#### ③ Image Thumbnailer")
        st.write("Batch image processing with progress.")
        badge("Media")
        st.button("Open →", key="btn3", width='stretch', on_click=lambda: set_program("③ Image Thumbnailer"))

    cols2 = st.columns(2)
    with cols2[0]:
        st.markdown("#### ④ Mini Issue Tracker")
        st.write("CRUD + filtering + simple metrics.")
        badge("CRUD")
        st.button("Open →", key="btn4", width='stretch', on_click=lambda: set_program("④ Mini Issue Tracker"))
    with cols2[1]:
        st.markdown("#### ⑤ Course Feedback Analyzer")
        st.write("Validate, aggregate, visualize, export.")
        badge("Analytics")
        st.button("Open →", key="btn5", width='stretch', on_click=lambda: set_program("⑤ Course Feedback Analyzer"))

    hr()
    st.info(
        "🎯 **How to use**: Pick a program from the sidebar or the cards above. "
        "Click **Run Simulation** to experience the exact behavior students should build locally."
    )

def set_program(label: str):
    st.session_state.program = label

# Ensure session program sync with sidebar
if "program" not in st.session_state:
    st.session_state.program = program
if program != st.session_state.program:
    st.session_state.program = program

# Utility: “Run Simulation” gate
def run_gate(key: str, description: str):
    st.markdown(
        f"<div style='padding:10px 14px; background:#F9FAFB; border:1px solid #E5E7EB; border-radius:12px; margin-bottom:10px;'>{description}</div>",
        unsafe_allow_html=True
    )
    colA, colB = st.columns([1,3])
    with colA:
        started = st.button("▶ Run Simulation", key=f"run_{key}")
    with colB:
        st.caption("Click to initialize the simulated environment and UI.")
    st.divider()
    return started

# =========================
# Program Screens
# =========================
def program_1():
    page_title("① Login & Profile", "Forms • Validation • Session State")
    started = run_gate("p1", "Simulate a login system that unlocks a profile editor and shows a preview card.")
    if not started and "p1_started" not in st.session_state:
        st.stop()
    st.session_state.p1_started = True

    # Defaults
    if "p1_authed" not in st.session_state:
        st.session_state.p1_authed = False
    if "p1_profile" not in st.session_state:
        st.session_state.p1_profile = {"name": "", "email": "", "dob": None}

    demo_tab, guide_tab = st.tabs(["Live Simulation", "Flow & Tips"])
    with demo_tab:
        st.subheader("Student View")
        if not st.session_state.p1_authed:
            with st.form("p1_login"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                ok = st.form_submit_button("Login")
            if ok:
                if len(u) >= 3 and len(p) >= 6:
                    st.session_state.p1_authed = True
                    st.success("Login successful.")
                else:
                    st.error("Username must be ≥ 3 and password ≥ 6.")
            st.stop()

        st.success("You are logged in.")
        st.markdown("#### Edit Profile")
        with st.form("p1_profile_form"):
            name = st.text_input("Full name", st.session_state.p1_profile["name"])
            email = st.text_input("Email", st.session_state.p1_profile["email"])
            dob = st.date_input("Date of birth", value=st.session_state.p1_profile["dob"] or date(2000,1,1))
            submitted = st.form_submit_button("Save")
        if submitted:
            if "@" not in email:
                st.warning("Enter a valid email address.")
            else:
                st.session_state.p1_profile = {"name": name, "email": email, "dob": dob}
                st.success("Profile saved.")

        st.markdown("#### Profile Preview")
        prof = st.session_state.p1_profile
        st.info(f"**Name:** {prof['name'] or '-'}\n\n**Email:** {prof['email'] or '-'}\n\n**DOB:** {prof['dob'] or '-'}")

    with guide_tab:
        st.markdown("""
**Flow of Explanation**
1. Render a login form. Validate length for username and password.
2. On success, flip a session flag to reveal the profile editor.
3. Store edits in `st.session_state` and display a preview panel.

**Key API**: `st.form`, `st.session_state`, `st.date_input`, `st.info`.
""")

def program_2():
    page_title("② CSV Cleaner & Visualizer", "Upload • Clean • Filter • Plot")
    started = run_gate("p2", "Simulate CSV inspection: describe a numeric column, filter by range, and plot a histogram.")
    if not started and "p2_started" not in st.session_state:
        st.stop()
    st.session_state.p2_started = True

    demo_tab, guide_tab = st.tabs(["Live Simulation", "Flow & Tips"])
    with demo_tab:
        use_sample = st.toggle("Use sample CSV", value=True)
        df = None
        if use_sample:
            df = sample_csv_cleaner()
            buf = io.StringIO()
            df.to_csv(buf, index=False)
            st.download_button("Download sample CSV", buf.getvalue(), file_name="csv_cleaner_sample.csv")
        else:
            file = st.file_uploader("Upload a CSV", type="csv")
            if file:
                try:
                    df = pd.read_csv(file)
                except Exception as e:
                    st.error(f"Could not read CSV: {e}")
                    st.stop()
        if df is None:
            st.info("Upload a CSV or enable the sample.")
            st.stop()

        st.write("Raw shape:", df.shape)
        if st.checkbox("Drop duplicate rows"):
            df = df.drop_duplicates()

        num_cols = df.select_dtypes(include="number").columns.tolist()
        col = st.selectbox("Numeric column to summarize", num_cols if num_cols else [None])

        if col:
            st.write("Describe:")
            st.dataframe(df[col].describe().to_frame())

            min_v, max_v = float(df[col].min()), float(df[col].max())
            lo, hi = st.slider("Filter range", min_v, max_v, (min_v, max_v))
            mask = df[col].between(lo, hi)
            st.write(f"Filtered rows: {int(mask.sum())} / {len(df)}")

            fig, ax = plt.subplots()
            ax.hist(df.loc[mask, col], bins=20)
            ax.set_title(f"Histogram of {col}")
            st.pyplot(fig)

        st.subheader("Preview")
        st.dataframe(df.head(50), width='stretch')

    with guide_tab:
        st.markdown("""
**Flow of Explanation**
1. Load CSV or use the provided sample.
2. Optionally remove duplicates.
3. Select a numeric column, view `describe()`, filter by range.
4. Plot a histogram of the filtered values and preview rows.

**Key API**: `st.file_uploader`, `pandas.describe`, `st.slider`, `st.pyplot`.
""")

def program_3():
    page_title("③ Image Thumbnailer", "Batch Process • Cache • Progress")
    started = run_gate("p3", "Simulate batch image thumbnail generation with a progress bar and gallery view.")
    if not started and "p3_started" not in st.session_state:
        st.stop()
    st.session_state.p3_started = True

    demo_tab, guide_tab = st.tabs(["Live Simulation", "Flow & Tips"])
    with demo_tab:
        use_samples = st.toggle("Use sample images", value=True)
        files = []
        if use_samples:
            samples = generate_placeholder_images(n=8, size=(256,256))
            files = [(f"sample_{i+1}.png", b) for i, b in enumerate(samples)]
            st.caption("Using generated placeholder images.")
        else:
            uploads = st.file_uploader("Upload images", type=["png","jpg","jpeg"], accept_multiple_files=True)
            if uploads:
                files = [(u.name, u.read()) for u in uploads]

        if not files:
            st.info("Upload images or enable samples.")
            st.stop()

        progress = st.progress(0)
        thumbs = []
        for i, (name, content) in enumerate(files, start=1):
            thumbs.append((name, make_thumb(content)))
            progress.progress(int(i/len(files) * 100))

        st.success(f"Processed {len(thumbs)} image(s).")
        cols = st.columns(4)
        for idx, (name, data) in enumerate(thumbs):
            with cols[idx % 4]:
                st.image(data, caption=name)

    with guide_tab:
        st.markdown("""
**Flow of Explanation**
1. Read image bytes from uploads (or generate sample images).
2. Create 128×128 thumbnails with a cached function.
3. Update a progress bar as each file is processed.
4. Display thumbnails in a responsive 4-column grid.

**Key API**: `st.file_uploader`, `@st.cache_data`, `st.progress`, `st.image`.
""")

def program_4():
    page_title("④ Mini Issue Tracker", "CRUD • Filter • Metrics")
    started = run_gate("p4", "Simulate a CSV-backed issue tracker: create issues, filter them, update status, and view metrics.")
    if not started and "p4_started" not in st.session_state:
        st.stop()
    st.session_state.p4_started = True

    if "issues_df" not in st.session_state:
        st.session_state.issues_df = pd.DataFrame(columns=["id","title","severity","status","assignee"])

    demo_tab, guide_tab = st.tabs(["Live Simulation", "Flow & Tips"])
    with demo_tab:
        if st.button("Load sample issues"):
            st.session_state.issues_df = pd.DataFrame([
                {"id": 1, "title": "Login page error", "severity": "High", "status": "Open", "assignee": "Ali"},
                {"id": 2, "title": "CSV import slow", "severity": "Medium", "status": "In Progress", "assignee": "Fatima"},
                {"id": 3, "title": "Logo misaligned", "severity": "Low", "status": "Done", "assignee": "Ravi"},
                {"id": 4, "title": "Dark mode toggle", "severity": "Low", "status": "Open", "assignee": "Sara"},
                {"id": 5, "title": "Histogram bins bug", "severity": "High", "status": "Open", "assignee": "Omar"},
            ])
            st.success("Sample issues loaded.")

        df = st.session_state.issues_df

        with st.form("new_issue"):
            st.markdown("#### Create Issue")
            title = st.text_input("Title")
            severity = st.selectbox("Severity", ["Low","Medium","High","Critical"])
            assignee = st.text_input("Assignee")
            add = st.form_submit_button("Add")
        if add:
            if title.strip():
                next_id = int(df["id"].max() + 1) if not df.empty else 1
                row = {"id": next_id, "title": title.strip(), "severity": severity, "status": "Open", "assignee": assignee.strip()}
                st.session_state.issues_df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
                st.success("Issue added.")
            else:
                st.error("Title is required.")

        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            by_sev = st.multiselect("Filter severity", ["Low","Medium","High","Critical"])
        with col2:
            by_status = st.multiselect("Filter status", ["Open","In Progress","Done"])
        with col3:
            by_assignee = st.text_input("Filter assignee contains")

        df = st.session_state.issues_df.copy()
        if by_sev:
            df = df[df["severity"].isin(by_sev)]
        if by_status:
            df = df[df["status"].isin(by_status)]
        if by_assignee:
            df = df[df["assignee"].str.contains(by_assignee, case=False, na=False)]

        st.markdown("#### Issues")
        st.dataframe(df.sort_values("id", ascending=False), width='stretch')

        st.markdown("#### Update Status")
        if not st.session_state.issues_df.empty:
            iid = st.number_input(
                "Issue id",
                min_value=int(st.session_state.issues_df["id"].min()),
                max_value=int(st.session_state.issues_df["id"].max()),
                step=1,
            )
            new_status = st.selectbox("New status", ["Open","In Progress","Done"])
            if st.button("Apply"):
                if (st.session_state.issues_df["id"] == iid).any():
                    st.session_state.issues_df.loc[st.session_state.issues_df["id"] == iid, "status"] = new_status
                    st.success("Status updated.")
                else:
                    st.error("No such id.")

        st.divider()
        open_count = (st.session_state.issues_df["status"] == "Open").sum()
        progress_count = (st.session_state.issues_df["status"] == "In Progress").sum()
        done_count = (st.session_state.issues_df["status"] == "Done").sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Open", int(open_count))
        c2.metric("In Progress", int(progress_count))
        c3.metric("Done", int(done_count))

    with guide_tab:
        st.markdown("""
**Flow of Explanation**
1. Create issues via a form; store in a DataFrame (simulating CSV).
2. Filter by severity, status, and assignee for quick discovery.
3. Update status by ID; show immediate feedback.
4. Summarize workload with `st.metric` cards.

**Key API**: `st.form`, `st.multiselect`, `st.dataframe`, `st.metric`.
""")

def program_5():
    page_title("⑤ Course Feedback Analyzer", "Validate • Aggregate • Visualize • Export")
    started = run_gate("p5", "Simulate a feedback analysis workflow with validation, charts, and a downloadable summary.")
    if not started and "p5_started" not in st.session_state:
        st.stop()
    st.session_state.p5_started = True

    demo_tab, guide_tab = st.tabs(["Live Simulation", "Flow & Tips"])
    with demo_tab:
        use_sample = st.toggle("Use sample feedback CSV", value=True)
        df = None
        if use_sample:
            df = sample_feedback()
            buf = io.StringIO()
            df.to_csv(buf, index=False)
            st.download_button("Download sample feedback CSV", buf.getvalue(), file_name="feedback_sample.csv")
        else:
            file = st.file_uploader("Upload feedback CSV", type="csv")
            if not file:
                st.info("Upload a CSV or enable the sample.")
                st.stop()
            try:
                df = pd.read_csv(file)
            except Exception as e:
                st.error(f"Could not read CSV: {e}")
                st.stop()

        required = {"student_id","instructor","clarity","pace","usefulness","comments"}
        if not required.issubset(df.columns):
            st.error(f"Missing required columns: {sorted(list(required - set(df.columns)))}")
            st.stop()

        for col in ["clarity","pace","usefulness"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        agg = df.groupby("instructor")[["clarity","pace","usefulness"]].mean().round(2)
        st.subheader("Average Ratings by Instructor")
        st.dataframe(agg, width='stretch')

        df["overall"] = df[["clarity","pace","usefulness"]].mean(axis=1)

        c1, c2 = st.columns(2)
        with c1:
            fig1, ax1 = plt.subplots()
            ax1.hist(df["overall"].dropna(), bins=10)
            ax1.set_title("Distribution of Overall Scores")
            st.pyplot(fig1)
        with c2:
            fig2, ax2 = plt.subplots()
            ax2.bar(agg.index, agg.mean(axis=1))
            ax2.set_title("Mean Score by Instructor")
            ax2.set_ylabel("Mean of clarity, pace, usefulness")
            st.pyplot(fig2)

        inst = st.selectbox("View comments for instructor", sorted(df["instructor"].dropna().unique()))
        if inst:
            st.subheader(f"Comments: {inst}")
            for c in df.loc[df["instructor"]==inst, "comments"].dropna().tolist():
                st.write(f"- {c}")

        report = agg.copy()
        report["mean_all"] = agg.mean(axis=1)
        csv_buf = io.StringIO()
        report.to_csv(csv_buf)
        st.download_button("Download summary CSV", csv_buf.getvalue(), file_name="feedback_summary.csv")

    with guide_tab:
        st.markdown("""
**Flow of Explanation**
1. Validate columns; coerce ratings to numeric.
2. Compute instructor-wise averages; display a summary table.
3. Plot overall distribution and mean-by-instructor bar chart.
4. Explore comments per instructor and export a CSV summary.

**Key API**: `pandas.groupby`, `st.selectbox`, `st.download_button`.
""")

# =========================
# Router
# =========================
if st.session_state.program in ("🏷️ Home", "Home"):
    home()
elif st.session_state.program.startswith("①"):
    program_1()
elif st.session_state.program.startswith("②"):
    program_2()
elif st.session_state.program.startswith("③"):
    program_3()
elif st.session_state.program.startswith("④"):
    program_4()
elif st.session_state.program.startswith("⑤"):
    program_5()
else:
    home()
