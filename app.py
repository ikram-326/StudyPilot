import streamlit as st
from datetime import date, timedelta
import json

# 1. Page configuration
st.set_page_config(
    page_title="StudyPilot - AI Study Planner",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Initialize session state & dynamic data
if "entered" not in st.session_state:
    st.session_state.entered = False
if "page" not in st.session_state:
    st.session_state.page = "Calendar"
if "selected_module" not in st.session_state:
    st.session_state.selected_module = None
if "modules" not in st.session_state:
    st.session_state.modules = []
if "exams" not in st.session_state:
    st.session_state.exams = []
if "today_hours" not in st.session_state:
    st.session_state.today_hours = 0.0

def load_demo_student():
    today = date.today()
    st.session_state.modules = [
        {
            "id": "math",
            "name": "Mathematics",
            "coef": 4,
            "color": "#3B82F6",
            "bg_light": "#EFF6FF",
            "icon": "📐",
            "readiness": 68,
            "docs": [
                {"title": "Chapter 3 - Linear Algebra", "type": "Lecture", "content": "Eigenvalues and eigenvectors are scalar and vector pairs where A*v = lambda*v. A matrix is diagonalizable if it has n linearly independent eigenvectors."},
                {"title": "Series 3 - Integrals", "type": "Tutorial (TD)", "content": "Integration by parts formula: integral of u dv = uv - integral of v du. Useful for products of polynomials and exponential functions."}
            ]
        },
        {
            "id": "phys",
            "name": "Physics",
            "coef": 3,
            "color": "#F97316",
            "bg_light": "#FFF7ED",
            "icon": "⚛️",
            "readiness": 48,
            "docs": [
                {"title": "Thermodynamics Laws", "type": "Lecture", "content": "First law of thermodynamics: delta U = Q - W, representing conservation of energy. Entropy of an isolated system always increases according to the second law."}
            ]
        },
        {
            "id": "eng",
            "name": "English",
            "coef": 2,
            "color": "#10B981",
            "bg_light": "#ECFDF5",
            "icon": "🌍",
            "readiness": 82,
            "docs": [
                {"title": "Academic Writing & Connectors", "type": "Lecture", "content": "Use contrast connectors like 'however', 'nevertheless', and 'on the other hand' to structure formal argumentative essays."}
            ]
        },
        {
            "id": "cs",
            "name": "Computer Science",
            "coef": 4,
            "color": "#8B5CF6",
            "bg_light": "#F5F3FF",
            "icon": "💻",
            "readiness": 55,
            "docs": [
                {"title": "Data Structures - Trees & Graphs", "type": "Past Exam", "content": "Binary Search Trees maintain sorted order with O(log n) average search time. Breadth-First Search uses a queue while Depth-First Search uses a stack."}
            ]
        }
    ]
    st.session_state.exams = [
        {"module_id": "math", "module_name": "Mathematics", "title": "Midterm Exam", "date": str(today + timedelta(days=3)), "weight": "40%", "color": "#3B82F6"},
        {"module_id": "phys", "module_name": "Physics", "title": "Thermodynamics Test", "date": str(today + timedelta(days=7)), "weight": "35%", "color": "#F97316"},
        {"module_id": "eng", "module_name": "English", "title": "Oral & Essay Exam", "date": str(today + timedelta(days=9)), "weight": "25%", "color": "#10B981"}
    ]
    st.session_state.today_hours = 3.0

# Helper functions for dynamic landing pills
def get_next_exam_text():
    if not st.session_state.exams:
        return "No upcoming exams yet"
    today = date.today()
    upcoming = []
    for ex in st.session_state.exams:
        ex_date = date.fromisoformat(ex["date"])
        days_left = (ex_date - today).days
        if days_left >= 0:
            upcoming.append((days_left, ex["module_name"]))
    if not upcoming:
        return "All exams completed!"
    upcoming.sort(key=lambda x: x[0])
    days, mod = upcoming[0]
    if days == 0:
        return f"{mod} exam is today!"
    return f"{mod} exam in {days} day{'s' if days > 1 else ''}"

def get_lowest_readiness_text():
    if not st.session_state.modules:
        return "Add your first module to track readiness"
    lowest = min(st.session_state.modules, key=lambda m: m["readiness"])
    return f"Readiness: {lowest['name']} {lowest['readiness']}%"

def get_today_plan_text():
    if st.session_state.today_hours <= 0:
        return "Today: 0h scheduled (add exams)"
    return f"Today: {st.session_state.today_hours:g}h of smart revision"

# 3. Custom CSS matching Figma design
def extract_text_from_file(uploaded_file):
    if uploaded_file.name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(uploaded_file)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            return f"PDF read error: {e}"
    return uploaded_file.read().decode("utf-8", errors="ignore")

sidebar_disp = "block" if st.session_state.entered else "none"
app_bg = "#F8FAFC" if st.session_state.entered else "radial-gradient(circle at 15% 25%, #DCEBFE 0%, transparent 45%), radial-gradient(circle at 85% 30%, #FCE7D8 0%, transparent 45%), radial-gradient(circle at 50% 85%, #DCFCE7 0%, #F8FAFC 60%)"

st.markdown(f"""
    <style>
    [data-testid="stSidebar"] {{
        display: {sidebar_disp};
    }}
    [data-testid="collapsedControl"] {{
        display: {sidebar_disp};
    }}
    .stApp {{
        background: {app_bg};
    }}
    .landing-wrapper {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 3rem 1rem 1rem 1rem;
    }}
    .ryze-badge {{
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid #E2E8F0;
        padding: 6px 18px;
        border-radius: 999px;
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 500;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }}
    .main-logo {{
        font-size: 4.8rem;
        font-weight: 800;
        color: #1E293B;
        letter-spacing: -2px;
        line-height: 1.05;
        margin-bottom: 1rem;
    }}
    .main-sub {{
        font-size: 1.25rem;
        color: #64748B;
        margin-bottom: 2.2rem;
        font-weight: 400;
    }}
    .pill-card {{
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid #E2E8F0;
        border-radius: 999px;
        padding: 8px 16px;
        font-size: 0.85rem;
        color: #334155;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }}
    .dot-blue {{ height: 8px; width: 8px; background-color: #3B82F6; border-radius: 50%; display: inline-block; }}
    .dot-green {{ height: 8px; width: 8px; background-color: #10B981; border-radius: 50%; display: inline-block; }}
    .dot-orange {{ height: 8px; width: 8px; background-color: #F97316; border-radius: 50%; display: inline-block; }}

    div.stButton > button[kind="primary"] {{
        background-color: #4F86F7;
        color: white;
        border: none;
        border-radius: 999px;
        padding: 0.75rem 2.2rem;
        font-size: 1rem;
        font-weight: 600;
        box-shadow: 0 8px 20px rgba(79, 134, 247, 0.35);
    }}
    .module-card {{
        background: white;
        border-radius: 16px;
        padding: 1.25rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
        margin-bottom: 0.5rem;
    }}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# SCREEN 1: LANDING (Dynamic Pills + English)
# ==========================================
if not st.session_state.entered:
    top_c1, top_c2, top_c3 = st.columns([1.3, 2, 1.3])
    with top_c1:
        st.markdown(f'<div style="margin-top: 35px;"><span class="pill-card"><span class="dot-blue"></span> {get_next_exam_text()}</span></div>', unsafe_allow_html=True)

    st.markdown("""
        <div class="landing-wrapper">
            <div class="ryze-badge">Ryze Hacks 2026 · AI in Education · Student Wellbeing</div>
            <div class="main-logo">StudyPilot</div>
            <div class="main-sub">Your classes, your exams and your life in one calm, smart plan.</div>
        </div>
    """, unsafe_allow_html=True)

    mid_c1, mid_c2, mid_c3 = st.columns([1.2, 1, 1.2])
    with mid_c2:
        if st.button("⌃  Swipe up to enter", type="primary", use_container_width=True):
            st.session_state.entered = True
            st.session_state.page = "Modules"
            st.rerun()
        st.markdown('<p style="text-align:center; color:#94A3B8; font-size:0.78rem; margin-top:8px;">scroll, swipe or click</p>', unsafe_allow_html=True)

    with mid_c3:
        st.markdown(f'<div style="text-align:right; margin-top: 10px;"><span class="pill-card"><span class="dot-green"></span> {get_today_plan_text()}</span></div>', unsafe_allow_html=True)

    bot_c1, bot_c2, bot_c3 = st.columns([1.3, 2, 1.3])
    with bot_c1:
        st.markdown(f'<div style="margin-top: 25px;"><span class="pill-card"><span class="dot-orange"></span> {get_lowest_readiness_text()}</span></div>', unsafe_allow_html=True)

# ==========================================
# MAIN APP (Sidebar + Pages)
# ==========================================
else:
    with st.sidebar:
        st.markdown("### 🎓 StudyPilot")
        st.divider()

        nav_options = ["Calendar", "Modules", "Study session", "Settings"]
        nav_icons = {"Calendar": "📅", "Modules": "📚", "Study session": "⏱️", "Settings": "⚙️"}

        for opt in nav_options:
            is_active = (st.session_state.page == opt)
            if st.button(
                f"{nav_icons[opt]}  {opt}",
                key=f"nav_{opt}",
                use_container_width=True,
                type="secondary" if not is_active else "primary"
            ):
                st.session_state.page = opt
                st.session_state.selected_module = None
                st.rerun()

                st.divider()
        if st.button("✨ Load Demo Student", use_container_width=True):
            load_demo_student()
            st.toast("Demo student data loaded!", icon="🎓")
            st.rerun()

        st.write("")
        st.write("")
        if st.button("⬅️ Back to Landing", use_container_width=True):
            st.session_state.entered = False
            st.rerun()

    # ------------------------------------------
    # PAGE: MODULES (Step 2 - Overview & Creation)
    # ------------------------------------------
    if st.session_state.page == "Modules":
        # A. VUE DÉTAILLÉE D'UN MODULE
        if st.session_state.selected_module is not None:
            mod = next((m for m in st.session_state.modules if m["id"] == st.session_state.selected_module), None)
            if mod is None:
                st.session_state.selected_module = None
                st.rerun()

            if st.button("← Back to all modules"):
                st.session_state.selected_module = None
                st.rerun()

            st.markdown(f"""
                <div style="border-left: 6px solid {mod['color']}; padding-left: 16px; margin: 12px 0 20px 0;">
                    <h1 style="margin:0;">{mod['icon']} {mod['name']}</h1>
                    <p style="color:#64748B; margin:4px 0 0 0;">Coefficient {mod['coef']} · {len(mod['docs'])} study material(s)</p>
                </div>
            """, unsafe_allow_html=True)

            col_left, col_right = st.columns([1.2, 1.8], gap="large")

            with col_left:
                st.subheader("📊 Module Settings & Progress")
                new_readiness = st.slider("Current readiness (%)", 0, 100, mod["readiness"], key=f"slider_{mod['id']}")
                new_coef = st.number_input("Coefficient", min_value=1, max_value=10, value=mod["coef"], key=f"coef_{mod['id']}")
                if new_readiness != mod["readiness"] or new_coef != mod["coef"]:
                    mod["readiness"] = new_readiness
                    mod["coef"] = new_coef
                    st.rerun()

                st.divider()
                if st.button("🧠 Generate Quiz on this Module", type="primary", use_container_width=True):
                    st.session_state.quiz_module_id = mod["id"]
                    st.session_state.page = "Study session"
                    st.rerun()

            with col_right:
                st.subheader("📂 Course Materials (Lectures, TD, Past Exams)")
                with st.expander("➕ Add new document (File or Text)", expanded=True):
                    doc_title = st.text_input("Document title", placeholder="e.g. Chapter 4 - Differential Equations")
                    doc_type = st.selectbox("Category", ["Lecture", "Tutorial (TD)", "Past Exam", "Summary Notes"])
                    uploaded_doc = st.file_uploader("Upload PDF or TXT file", type=["pdf", "txt", "md"], key=f"up_{mod['id']}")
                    pasted_text = st.text_area("Or paste course notes directly", height=100, placeholder="Paste key formulas, definitions or excerpts here...")

                    if st.button("Save document", use_container_width=True):
                        content = ""
                        if uploaded_doc is not None:
                            content = extract_text_from_file(uploaded_doc)
                        elif pasted_text.strip():
                            content = pasted_text.strip()

                        if doc_title.strip() and content:
                            mod["docs"].append({
                                "title": doc_title.strip(),
                                "type": doc_type,
                                "content": content
                            })
                            st.success(f"Added '{doc_title}'!")
                            st.rerun()
                        else:
                            st.warning("Please enter a title and upload a file or paste text.")

                if not mod["docs"]:
                    st.info("No documents uploaded yet for this module.")
                else:
                    for i, doc in enumerate(mod["docs"]):
                        with st.container(border=True):
                            d_col1, d_col2 = st.columns([4, 1])
                            with d_col1:
                                st.markdown(f"**{doc['title']}** `{doc['type']}`")
                                preview = doc["content"][:180] + ("..." if len(doc["content"]) > 180 else "")
                                st.caption(preview)
                            with d_col2:
                                if st.button("🗑️", key=f"del_{mod['id']}_{i}", help="Delete document"):
                                    mod["docs"].pop(i)
                                    st.rerun()

        # B. VUE GRILLE DE TOUS LES MODULES
        else:
            col_title, col_add = st.columns([3, 1])
            with col_title:
                st.title("📚 My Modules")
                st.caption("Manage your subjects, coefficients, study materials and readiness.")
            with col_add:
                with st.popover("➕ Add new module", use_container_width=True):
                    new_name = st.text_input("Module name", placeholder="e.g. Algorithms")
                    new_coef = st.number_input("Coefficient", min_value=1, max_value=10, value=3)
                    new_icon = st.selectbox("Icon", ["📐", "⚛️", "💻", "🌍", "🧪", "📊", "📖", "⚖️"])
                    new_color = st.color_picker("Module color", "#3B82F6")
                    new_readiness = st.slider("Initial readiness (%)", 0, 100, 20)
                    if st.button("Create module", type="primary", use_container_width=True):
                        if new_name.strip():
                            st.session_state.modules.append({
                                "id": new_name.lower().replace(" ", "_") + str(len(st.session_state.modules)),
                                "name": new_name.strip(),
                                "coef": new_coef,
                                "color": new_color,
                                "bg_light": "#F8FAFC",
                                "icon": new_icon,
                                "readiness": new_readiness,
                                "docs": []
                            })
                            st.rerun()

            st.divider()

            if not st.session_state.modules:
                st.info("👋 You don't have any modules yet! Click **'➕ Add new module'** above or **'✨ Load Demo Student'** in the sidebar.")
            else:
                cols = st.columns(2)
                for idx, mod in enumerate(st.session_state.modules):
                    with cols[idx % 2]:
                        st.markdown(f"""
                            <div class="module-card" style="border-top: 4px solid {mod['color']};">
                                <div style="display:flex; justify-content:space-between; align-items:center;">
                                    <h3 style="margin:0; color:#1E293B;">{mod['icon']} {mod['name']}</h3>
                                    <span style="background:{mod['color']}20; color:{mod['color']}; padding:3px 10px; border-radius:999px; font-size:0.8rem; font-weight:600;">Coef {mod['coef']}</span>
                                </div>
                                <p style="color:#64748B; font-size:0.9rem; margin: 10px 0 6px 0;">
                                    📄 {len(mod['docs'])} document(s) uploaded · Readiness: <b>{mod['readiness']}%</b>
                                </p>
                            </div>
                        """, unsafe_allow_html=True)
                        st.progress(mod["readiness"] / 100)
                        if st.button(f"Open {mod['name']} →", key=f"open_{mod['id']}", use_container_width=True):
                            st.session_state.selected_module = mod["id"]
                            st.rerun()
                        st.write("")

    elif st.session_state.page == "Calendar":
        st.title("📅 Exam Calendar & Smart Plan")
        st.info("Coming in **Step 4**: Interactive exam scheduler (+ Add exam), automatic revision generator, and daily detailed timeline.")

    # ------------------------------------------
    # PAGE: STUDY SESSION (Placeholder for Step 5)
    # ------------------------------------------
    elif st.session_state.page == "Study session":
        st.title("⏱️ Adaptive Study Session")
        st.info("Coming in **Step 5**: 10-second Wellbeing Check-in (Energy/Stress), Pomodoro Timer, and AI Quiz Generator from your uploaded docs.")

    # ------------------------------------------
    # PAGE: SETTINGS (JSON Export / Import)
    # ------------------------------------------
    elif st.session_state.page == "Settings":
        st.title("⚙️ Settings & Data Backup")
        st.write("Save your modules, exams and progress locally as a JSON file so you never lose your data.")
        col1, col2 = st.columns(2)
        with col1:
            export_data = json.dumps({
                "modules": st.session_state.modules,
                "exams": st.session_state.exams,
                "today_hours": st.session_state.today_hours
            }, indent=2)
            st.download_button(
                label="⬇️ Export my data (.json)",
                data=export_data,
                file_name="studypilot_backup.json",
                mime="application/json",
                use_container_width=True
            )
        with col2:
            uploaded_json = st.file_uploader("⬆️ Import data (.json)", type=["json"])
            if uploaded_json is not None:
                data = json.load(uploaded_json)
                st.session_state.modules = data.get("modules", [])
                st.session_state.exams = data.get("exams", [])
                st.session_state.today_hours = data.get("today_hours", 0.0)
                st.success("Data restored successfully!")
                st.rerun()