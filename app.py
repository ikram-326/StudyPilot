import streamlit as st
from datetime import date, timedelta
import calendar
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
if "night_mode" not in st.session_state:
    st.session_state.night_mode = False
if "selected_date" not in st.session_state:
    st.session_state.selected_date = str(date.today())
if "revision_plan" not in st.session_state:
    st.session_state.revision_plan = {}
if "missed_shift" not in st.session_state:
    st.session_state.missed_shift = 0

def generate_smart_plan():
    today = date.today()
    plan = {}
    if not st.session_state.exams or not st.session_state.modules:
        st.session_state.revision_plan = {}
        st.session_state.today_hours = 0.0
        return

    mod_map = {m["id"]: m for m in st.session_state.modules}
    weight_mult = {"Small · 20%": 0.8, "Medium · 50%": 1.0, "Large · 70%": 1.3}

    # Placer les examens dans le planning
    upcoming_exams = []
    for ex in st.session_state.exams:
        d_str = ex["date"]
        plan.setdefault(d_str, []).append({
            "type": "exam",
            "module_name": ex["module_name"],
            "title": f"{ex['module_name'].upper()} EXAM",
            "color": ex["color"],
            "hours": 0
        })
        ex_date = date.fromisoformat(d_str)
        if ex_date > today:
            upcoming_exams.append((ex_date, ex))

    if not upcoming_exams:
        st.session_state.revision_plan = plan
        return

    max_date = max(d for d, _ in upcoming_exams)
    total_days = min((max_date - today).days, 21)

    for offset in range(total_days):
        cur_day = today + timedelta(days=offset)
        cur_str = str(cur_day)
        # Si un examen a lieu ce jour-là, pas de grosse séance en plus
        if any(item["type"] == "exam" for item in plan.get(cur_str, [])):
            continue

        # Jour de repos léger la veille du premier examen si décalage pair
        if offset == 3 and st.session_state.missed_shift == 0:
            plan.setdefault(cur_str, []).append({
                "type": "rest",
                "module_name": "Rest day",
                "title": "Rest day",
                "color": "#94A3B8",
                "hours": 0
            })
            continue

        # Calcul du score de priorité : coefficient x urgence x retard
        scored = []
        for ex_date, ex in upcoming_exams:
            days_until = (ex_date - cur_day).days
            if days_until > 0:
                mod = mod_map.get(ex["module_id"], {"coef": 3, "readiness": 50})
                coef = mod.get("coef", 3)
                deficit = max(0.2, (100 - mod.get("readiness", 50)) / 100.0)
                urgency = 1.0 / days_until
                w = weight_mult.get(ex.get("weight", "Medium · 50%"), 1.0)
                score = coef * urgency * deficit * w * (1 + 0.15 * st.session_state.missed_shift)
                scored.append((score, ex, mod))

        scored.sort(key=lambda x: x[0], reverse=True)
        daily_cap = 3.5
        used = 0.0
        for score, ex, mod in scored[:2]:
            if used >= daily_cap:
                break
            dur = 1.5 if score > 1.2 else 1.0
            if used + dur > daily_cap:
                dur = 1.0
            doc_hint = mod["docs"][0]["title"] if mod.get("docs") else "Key concepts"
            plan.setdefault(cur_str, []).append({
                "type": "study",
                "module_id": ex["module_id"],
                "module_name": ex["module_name"],
                "title": f"{ex['module_name']} · {doc_hint}",
                "short": f"{ex['module_name']} {dur:g}h",
                "color": ex["color"],
                "hours": dur
            })
            used += dur

    st.session_state.revision_plan = plan
    today_items = plan.get(str(today), [])
    st.session_state.today_hours = sum(it["hours"] for it in today_items if it["type"] == "study")
if "quiz_module_id" not in st.session_state:
    st.session_state.quiz_module_id = None
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_index" not in st.session_state:
    st.session_state.quiz_index = 0
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0
if "error_notebook" not in st.session_state:
    st.session_state.error_notebook = []
if "session_active" not in st.session_state:
    st.session_state.session_active = False

def get_adapted_advice(energy, stress, duration_min):
    if stress >= 4:
        return "High stress detected: take a 5-minute breathing break first, then do a light flashcard & easy quiz session.", "Light Review & Flashcards"
    if energy <= 2 or duration_min <= 30:
        return f"Low energy or short window ({duration_min} min): focusing on quick recall questions and key definitions.", "Short Active Recall"
    if energy >= 4 and stress <= 2:
        return f"Peak energy ({duration_min} min): tackling your hardest module topics and past exam exercises!", "Deep Focus & Past Exam Practice"
    return f"Balanced state ({duration_min} min): 1 core exercise from your tutorials, followed by targeted quiz questions.", "Balanced Practice + Quiz"

def generate_quiz_from_module(mod):
    questions = []
    # 1. Priorité aux questions ratées auparavant (Carnet d'erreurs)
    past_mistakes = [q for q in st.session_state.error_notebook if q.get("module_id") == mod["id"]]
    for m_q in past_mistakes[:2]:
        q_copy = dict(m_q)
        q_copy["is_retry"] = True
        questions.append(q_copy)

    # 2. Questions tirées des documents uploadés dans ce module
    for doc in mod.get("docs", []):
        sentences = [s.strip() for s in doc["content"].replace("\n", " ").split(".") if len(s.strip()) > 25]
        for s in sentences[:2]:
            words = s.split()
            if len(words) >= 6:
                target_word = max(words[1:-1], key=len).strip(",;:()")
                masked = s.replace(target_word, "________", 1)
                questions.append({
                    "module_id": mod["id"],
                    "source": f"{doc['title']} ({doc['type']})",
                    "question": f"Complete this key statement from your course:\n\"{masked}.\"",
                    "options": [
                        target_word,
                        "Conservation of momentum",
                        "Linear independence",
                        "Asymptotic complexity"
                    ] if target_word not in ["Conservation of momentum", "Linear independence", "Asymptotic complexity"] else [
                        target_word,
                        "Thermodynamic equilibrium",
                        "Eigenvalue decomposition",
                        "Entropy reduction"
                    ],
                    "answer": target_word,
                    "hint": f"Look at the section in {doc['title']} (starts with '{target_word[:2]}...').",
                    "is_retry": False
                })

    # 3. Question de secours si le module n'a pas encore de document
    if not questions:
        questions.append({
            "module_id": mod["id"],
            "source": f"{mod['name']} · General Syllabus",
            "question": f"What is the best active recall strategy to boost your {mod['name']} readiness ({mod['readiness']}%)?",
            "options": [
                "Testing yourself on past exams without looking at notes",
                "Re-reading the lecture passively 5 times",
                "Highlighting every single sentence",
                "Studying only the night before"
            ],
            "answer": "Testing yourself on past exams without looking at notes",
            "hint": "Active retrieval strengthens memory far more than passive reading.",
            "is_retry": False
        })
    return questions[:6]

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
is_night = st.session_state.night_mode and st.session_state.entered
app_bg = "#13172B" if is_night else ("#F6F8FC" if st.session_state.entered else "radial-gradient(circle at 15% 25%, #DCEBFE 0%, transparent 45%), radial-gradient(circle at 85% 30%, #FCE7D8 0%, transparent 45%), radial-gradient(circle at 50% 85%, #DCFCE7 0%, #F8FAFC 60%)")
card_bg = "#1D233D" if is_night else "#FFFFFF"
text_main = "#F1F5F9" if is_night else "#1E293B"
text_muted = "#94A3B8" if is_night else "#64748B"
border_col = "#2E3659" if is_night else "#E2E8F0"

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
    [data-testid="stSidebar"] {{
        background-color: {"#181D36" if is_night else "#FFFFFF"} !important;
    }}
    .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp label {{
        color: {text_main};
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
            generate_smart_plan()
            st.toast("Demo student data loaded!", icon="🎓")
            st.rerun()

        st.write("")
        st.write("")
        st.session_state.night_mode = st.toggle("🌙 Night mode", value=st.session_state.night_mode)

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
        if st.session_state.exams and not st.session_state.revision_plan:
            generate_smart_plan()

        today = date.today()
        sel_date = date.fromisoformat(st.session_state.selected_date)

        # Disposition 2 colonnes : Calendrier à gauche (2.3) + Programme du jour à droite (1.1)
        cal_col, day_col = st.columns([2.3, 1.1], gap="large")

        with cal_col:
            # En-tête : Nombre d'examens + Mois + Boutons Today & + Add exam
            h_left, h_mid, h_right = st.columns([2.5, 0.8, 1.1])
            with h_left:
                st.caption(f"{len(st.session_state.exams)} exam(s) coming up")
                st.markdown(f"<h1 style='margin-top:-10px; color:{text_main};'>{sel_date.strftime('%B %Y')}</h1>", unsafe_allow_html=True)
            with h_mid:
                st.write("")
                if st.button("Today", use_container_width=True):
                    st.session_state.selected_date = str(today)
                    st.rerun()
            with h_right:
                st.write("")
                with st.popover("➕ Add exam", use_container_width=True):
                    st.subheader("Add an exam")
                    if not st.session_state.modules:
                        st.warning("Create a module first (or click 'Load Demo Student').")
                    else:
                        mod_names = [f"{m['icon']} {m['name']} · coef {m['coef']}" for m in st.session_state.modules]
                        chosen_idx = st.selectbox("Module", range(len(mod_names)), format_func=lambda i: mod_names[i])
                        chosen_mod = st.session_state.modules[chosen_idx]

                        ex_date = st.date_input("Exam date", value=today + timedelta(days=5), min_value=today)
                        ex_weight = st.radio(
                            "How much does this exam count in the module grade?",
                            ["Small · 20%", "Medium · 50%", "Large · 70%"],
                            index=1,
                            horizontal=True
                        )
                        st.caption(f"Your progress in this module so far: **{chosen_mod['readiness']}%**")
                        st.progress(chosen_mod["readiness"] / 100)

                        days_est = max(1, (ex_date - today).days)
                        st.info(f"✨ Your revision plan will be generated automatically over the next **{days_est} day(s)**, prioritizing weak topics.")

                        if st.button("➕ Add exam and plan", type="primary", use_container_width=True):
                            st.session_state.exams.append({
                                "module_id": chosen_mod["id"],
                                "module_name": chosen_mod["name"],
                                "title": f"{chosen_mod['name']} Exam",
                                "date": str(ex_date),
                                "weight": ex_weight,
                                "color": chosen_mod["color"]
                            })
                            generate_smart_plan()
                            st.rerun()

            # Cartes des examens à venir (comme en haut de ton Figma)
            if st.session_state.exams:
                ex_cols = st.columns(min(len(st.session_state.exams), 3))
                for idx, ex in enumerate(st.session_state.exams[:3]):
                    d_left = (date.fromisoformat(ex["date"]) - today).days
                    d_label = "Today" if d_left == 0 else (f"in {d_left} days" if d_left > 0 else "Passed")
                    mod_obj = next((m for m in st.session_state.modules if m["id"] == ex["module_id"]), {"coef": 3})
                    with ex_cols[idx]:
                        st.markdown(f"""
                            <div style="background:{card_bg}; border:1px solid {border_col}; border-radius:12px; padding:10px 14px; border-left:4px solid {ex['color']}; margin-bottom:14px;">
                                <div style="font-weight:700; color:{text_main}; font-size:0.95rem;">{ex['module_name']}</div>
                                <div style="color:{text_muted}; font-size:0.78rem;">{date.fromisoformat(ex['date']).strftime('%b %d')} · {d_label} · coef {mod_obj['coef']}</div>
                            </div>
                        """, unsafe_allow_html=True)

            # Grille mensuelle du calendrier (Mon -> Sun)
            cal_matrix = calendar.monthcalendar(sel_date.year, sel_date.month)
            days_header = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            h_cols = st.columns(7)
            for i, d_name in enumerate(days_header):
                h_cols[i].markdown(f"<p style='text-align:center; color:{text_muted}; font-size:0.8rem; font-weight:600; margin-bottom:4px;'>{d_name}</p>", unsafe_allow_html=True)

            for week in cal_matrix:
                w_cols = st.columns(7)
                for i, day_num in enumerate(week):
                    with w_cols[i]:
                        if day_num == 0:
                            st.write("")
                        else:
                            cell_date = date(sel_date.year, sel_date.month, day_num)
                            cell_str = str(cell_date)
                            items = st.session_state.revision_plan.get(cell_str, [])
                            is_sel = (cell_str == st.session_state.selected_date)

                            # Badge visuel sous le numéro du jour
                            badge_html = ""
                            for it in items[:1]:
                                if it["type"] == "exam":
                                    badge_html = f"<div style='background:{it['color']}; color:white; font-size:0.65rem; font-weight:700; padding:2px 5px; border-radius:5px; text-align:center; margin-top:2px;'>{it['title'][:12]}</div>"
                                elif it["type"] == "rest":
                                    badge_html = f"<div style='color:{text_muted}; font-size:0.68rem; text-align:center; margin-top:2px;'>Rest day</div>"
                                else:
                                    badge_html = f"<div style='color:{it['color']}; font-size:0.68rem; font-weight:600; text-align:center; margin-top:2px;'>{it['short']}</div>"

                            if st.button(f"{day_num}", key=f"day_{cell_str}", use_container_width=True, type="primary" if is_sel else "secondary"):
                                st.session_state.selected_date = cell_str
                                st.rerun()
                            if badge_html:
                                st.markdown(badge_html, unsafe_allow_html=True)

        # PANNEAU DE DROITE : Programme détaillé du jour sélectionné (Figma right panel)
        with day_col:
            st.markdown(f"""
                <div style="background:{card_bg}; border:1px solid {border_col}; border-radius:18px; padding:18px;">
                    <h3 style="margin:0; color:{text_main};">{sel_date.strftime('%A, %d %B')}</h3>
                    <p style="color:#4F86F7; font-size:0.82rem; margin-top:4px;">✦ Generated for you · {sum(x['hours'] for x in st.session_state.revision_plan.get(str(sel_date), [])):g}h of study</p>
                </div>
            """, unsafe_allow_html=True)
            st.write("")

            day_events = st.session_state.revision_plan.get(str(sel_date), [])

            # Emploi du temps fixe + séances générées
            schedule_blocks = [("08:00", "Classes", "From your timetable", "#94A3B8")]
            hour_cursor = 14
            for ev in day_events:
                if ev["type"] == "exam":
                    schedule_blocks.append(("09:00", ev["title"], "Official exam slot", ev["color"]))
                elif ev["type"] == "rest":
                    schedule_blocks.append(("15:00", "Rest & Recovery", "Protected break before exam", "#10B981"))
                else:
                    schedule_blocks.append((f"{hour_cursor:02d}:00", ev["title"], f"Smart revision · {ev['hours']:g}h", ev["color"]))
                    hour_cursor += 2
            schedule_blocks.append(("18:00", "Sport", "Fixed activity", "#94A3B8"))
            schedule_blocks.append(("23:00", "Sleep", "Protected time", "#64748B"))

            for time_lbl, title_lbl, sub_lbl, col_hex in schedule_blocks:
                st.markdown(f"""
                    <div style="display:flex; gap:10px; align-items:flex-start; margin-bottom:10px;">
                        <span style="color:{text_muted}; font-size:0.75rem; min-width:38px; padding-top:8px;">{time_lbl}</span>
                        <div style="flex:1; background:{col_hex}18; border-left:4px solid {col_hex}; border-radius:10px; padding:8px 12px;">
                            <div style="font-weight:700; color:{text_main}; font-size:0.85rem;">{title_lbl}</div>
                            <div style="color:{text_muted}; font-size:0.75rem;">{sub_lbl}</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            st.divider()
            total_h = sum(x["hours"] for x in day_events)
            load_label = "Light" if total_h <= 1.5 else ("Balanced" if total_h <= 3.0 else "Intense")
            st.caption(f"**Daily load · {load_label}** ({total_h:g}h / 3.5h max)")
            st.progress(min(1.0, total_h / 3.5))

            c_miss, c_start = st.columns(2)
            with c_miss:
                if st.button("🔄 Missed session", use_container_width=True, help="Rebalance remaining days"):
                    st.session_state.missed_shift += 1
                    generate_smart_plan()
                    st.toast("Plan rebalanced automatically!", icon="🔄")
                    st.rerun()
            with c_start:
                if st.button("✦ Start session", type="primary", use_container_width=True):
                    st.session_state.page = "Study session"
                    st.rerun()

    # ------------------------------------------
    # PAGE: STUDY SESSION (Placeholder for Step 5)
    # ------------------------------------------
    elif st.session_state.page == "Study session":
        st.caption("Right before you start")
        st.markdown(f"<h1 style='margin-top:-10px; color:{text_main};'>⏱️ Study session</h1>", unsafe_allow_html=True)

        if not st.session_state.modules:
            st.warning("Add a module first (or click **'✨ Load Demo Student'** in the sidebar) to start a study session.")
        else:
            left_checkin, right_quiz = st.columns([1.05, 1.55], gap="large")

            # COLONNE GAUCHE : Quick Check-in (10 secondes) + Minuteur Pomodoro
            with left_checkin:
                st.markdown(f"""
                    <div style="background:{card_bg}; border:1px solid {border_col}; border-radius:18px; padding:18px; margin-bottom:14px;">
                        <h3 style="margin:0; color:{text_main};">Quick check-in</h3>
                        <p style="color:{text_muted}; font-size:0.82rem; margin-top:2px;">10 seconds so the session fits how you feel</p>
                    </div>
                """, unsafe_allow_html=True)

                mod_ids = [m["id"] for m in st.session_state.modules]
                default_idx = mod_ids.index(st.session_state.quiz_module_id) if st.session_state.quiz_module_id in mod_ids else 0
                selected_mod = st.selectbox(
                    "Target module",
                    st.session_state.modules,
                    index=default_idx,
                    format_func=lambda m: f"{m['icon']} {m['name']} (Readiness: {m['readiness']}%)"
                )
                st.session_state.quiz_module_id = selected_mod["id"]

                energy = st.radio("How is your energy? (1 = Exhausted, 5 = Full)", [1, 2, 3, 4, 5], index=2, horizontal=True)
                stress = st.radio("How stressed do you feel? (1 = Calm, 5 = Very stressed)", [1, 2, 3, 4, 5], index=1, horizontal=True)
                duration = st.radio("How much time do you have?", [30, 45, 60, 90], index=2, format_func=lambda x: f"{x} min", horizontal=True)

                advice_text, mode_badge = get_adapted_advice(energy, stress, duration)
                st.info(f"✦ **Your adapted session · {duration} min ({mode_badge})**\n\n{advice_text}")

                if st.button("✦ Start / Generate Quiz Session", type="primary", use_container_width=True):
                    st.session_state.quiz_questions = generate_quiz_from_module(selected_mod)
                    st.session_state.quiz_index = 0
                    st.session_state.quiz_score = 0
                    st.session_state.session_active = True
                    st.rerun()

                # Petit minuteur Pomodoro intégré
                with st.expander("⏳ Focus Timer (25 min work / 5 min break)"):
                    t_col1, t_col2 = st.columns(2)
                    t_col1.metric("Focus Block", "25:00 min")
                    t_col2.metric("Rest Break", "05:00 min")
                    st.caption("Tip: Complete the quiz on the right during your 25-minute focus sprint.")

            # COLONNE DROITE : Quiz interactif basé sur les documents du module
            with right_quiz:
                if not st.session_state.session_active or not st.session_state.quiz_questions:
                    st.markdown(f"""
                        <div style="background:{card_bg}; border:1px solid {border_col}; border-radius:18px; padding:40px 24px; text-align:center;">
                            <h3 style="color:{text_main};">Ready when you are</h3>
                            <p style="color:{text_muted};">Complete your 10-second check-in on the left and click <b>Start / Generate Quiz Session</b> to practice questions extracted from your uploaded courses.</p>
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    qs = st.session_state.quiz_questions
                    idx = st.session_state.quiz_index

                    if idx < len(qs):
                        q = qs[idx]
                        st.markdown(f"""
                            <div style="background:{card_bg}; border:1px solid {border_col}; border-radius:18px; padding:20px;">
                                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                                    <span style="background:{selected_mod['color']}20; color:{selected_mod['color']}; padding:4px 12px; border-radius:999px; font-size:0.8rem; font-weight:700;">
                                        {selected_mod['name']} · Question {idx + 1} / {len(qs)}
                                    </span>
                                    <span style="color:{text_muted}; font-size:0.8rem;">{"🔁 Error Notebook Retry" if q.get("is_retry") else "⏱️ Active Recall"}</span>
                                </div>
                                <h3 style="color:{text_main}; margin-top:8px;">{q['question']}</h3>
                            </div>
                        """, unsafe_allow_html=True)
                        st.progress((idx + 1) / len(qs))

                        user_choice = st.radio("Choose your answer:", q["options"], key=f"q_choice_{idx}")
                        st.caption(f"📄 Based on your document: **{q['source']}**")

                        b_hint, b_check = st.columns([1, 1.5])
                        with b_hint:
                            if st.button("💡 Hint", use_container_width=True):
                                st.info(q["hint"])
                        with b_check:
                            if st.button("Check answer →", type="primary", use_container_width=True):
                                if user_choice == q["answer"]:
                                    st.session_state.quiz_score += 1
                                    # Retirer du carnet d'erreurs si réussie
                                    st.session_state.error_notebook = [
                                        e for e in st.session_state.error_notebook if e["question"] != q["question"]
                                    ]
                                    st.toast("Correct! +5% readiness boost", icon="✅")
                                else:
                                    # Ajouter au carnet d'erreurs pour la prochaine fois
                                    if not any(e["question"] == q["question"] for e in st.session_state.error_notebook):
                                        st.session_state.error_notebook.append(q)
                                    st.toast(f"Saved to Error Notebook! Correct: {q['answer']}", icon="📌")
                                st.session_state.quiz_index += 1
                                st.rerun()
                    else:
                        # Résultat final & Mise à jour automatique du score de préparation
                        total_q = len(qs)
                        score = st.session_state.quiz_score
                        pct = int((score / total_q) * 100)
                        boost = 6 if pct >= 70 else 2
                        selected_mod["readiness"] = min(100, selected_mod["readiness"] + boost)
                        generate_smart_plan()

                        st.success(f"🎉 **Session Complete! Score: {score}/{total_q} ({pct}%)**")
                        st.write(f"Your **{selected_mod['name']}** readiness increased by **+{boost}%** (now **{selected_mod['readiness']}%**), and your revision plan has been updated automatically!")
                        if st.session_state.error_notebook:
                            st.warning(f"📌 **{len(st.session_state.error_notebook)} question(s)** saved in your Error Notebook — they will reappear automatically in your next quiz.")

                        if st.button("🔄 Practice another set", type="primary"):
                            st.session_state.session_active = False
                            st.rerun()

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