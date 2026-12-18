import streamlit as st

# 1. Configuration de la page
st.set_page_config(
    page_title="StudyPilot - AI Study Planner",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Initialisation de la navigation
if "entered" not in st.session_state:
    st.session_state.entered = False
if "page" not in st.session_state:
    st.session_state.page = "Calendar"

# 3. Style CSS sur mesure fidèle à ta maquette Figma
st.markdown("""
    <style>
    /* Cacher la barre latérale sur l'écran d'accueil (Landing) */
    [data-testid="stSidebar"] {
        display: """ + ("block" if st.session_state.entered else "none") + """;
    }
    [data-testid="collapsedControl"] {
        display: """ + ("block" if st.session_state.entered else "none") + """;
    }

    /* Fond dégradé doux pastel (bleu / pêche / menthe) */
    .stApp {
        background: """ + ("#F8FAFC" if st.session_state.entered else "radial-gradient(circle at 15% 25%, #DCEBFE 0%, transparent 45%), radial-gradient(circle at 85% 30%, #FCE7D8 0%, transparent 45%), radial-gradient(circle at 50% 85%, #DCFCE7 0%, #F8FAFC 60%)") + """;
    }

    /* Conteneur central de l'écran d'accueil */
    .landing-wrapper {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 3rem 1rem 1rem 1rem;
        position: relative;
    }

    /* Badge supérieur Ryze Hacks */
    .ryze-badge {
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid #E2E8F0;
        padding: 6px 18px;
        border-radius: 999px;
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 500;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }

    /* Grand titre StudyPilot */
    .main-logo {
        font-size: 4.8rem;
        font-weight: 800;
        color: #1E293B;
        letter-spacing: -2px;
        line-height: 1.05;
        margin-bottom: 1rem;
    }

    /* Sous-titre */
    .main-sub {
        font-size: 1.25rem;
        color: #64748B;
        margin-bottom: 2.2rem;
        font-weight: 400;
    }

    /* Pilules flottantes (pills) comme sur Figma */
    .pill-card {
        background: rgba(255, 255, 255, 0.9);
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
    }
    .dot-blue { height: 8px; width: 8px; background-color: #3B82F6; border-radius: 50%; display: inline-block; }
    .dot-green { height: 8px; width: 8px; background-color: #10B981; border-radius: 50%; display: inline-block; }
    .dot-orange { height: 8px; width: 8px; background-color: #F97316; border-radius: 50%; display: inline-block; }

    /* Bouton principal bleu arrondi (Swipe up to enter) */
    div.stButton > button[kind="primary"] {
        background-color: #4F86F7;
        color: white;
        border: none;
        border-radius: 999px;
        padding: 0.75rem 2.2rem;
        font-size: 1rem;
        font-weight: 600;
        box-shadow: 0 8px 20px rgba(79, 134, 247, 0.35);
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #3B73E6;
        transform: translateY(-2px);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# ÉCRAN 1 : LANDING (Fidèle au Figma)
# ==========================================
if not st.session_state.entered:
    # Ligne supérieure : pilule gauche
    top_c1, top_c2, top_c3 = st.columns([1.2, 2, 1.2])
    with top_c1:
        st.markdown('<div style="margin-top: 40px;"><span class="pill-card"><span class="dot-blue"></span> Maths exam in 3 days</span></div>', unsafe_allow_html=True)

    # Centre : Badge + Titre + Sous-titre
    st.markdown("""
        <div class="landing-wrapper">
            <div class="ryze-badge">Ryze Hacks 2026 · AI in Education · Student Wellbeing</div>
            <div class="main-logo">StudyPilot</div>
            <div class="main-sub">Your classes, your exams and your life in one calm, smart plan.</div>
        </div>
    """, unsafe_allow_html=True)

    # Bouton central "Swipe up to enter" + pilule droite
    mid_c1, mid_c2, mid_c3 = st.columns([1.2, 1, 1.2])
    with mid_c2:
        if st.button("⌃  Swipe up to enter", type="primary", use_container_width=True):
            st.session_state.entered = True
            st.session_state.page = "Calendar"
            st.rerun()
        st.markdown('<p style="text-align:center; color:#94A3B8; font-size:0.78rem; margin-top:8px;">scroll, swipe or click</p>', unsafe_allow_html=True)

    with mid_c3:
        st.markdown('<div style="text-align:right; margin-top: 10px;"><span class="pill-card"><span class="dot-green"></span> Today: 3h of smart revision</span></div>', unsafe_allow_html=True)

    # Bas : pilule Readiness
    bot_c1, bot_c2, bot_c3 = st.columns([1.2, 2, 1.2])
    with bot_c1:
        st.markdown('<div style="margin-top: 30px;"><span class="pill-card"><span class="dot-orange"></span> Readiness: Physics 48%</span></div>', unsafe_allow_html=True)

# ==========================================
# APPLICATION PRINCIPALE (Après le clic)
# ==========================================
else:
    # Barre latérale identique à ton écran "2 - Calendar - Light"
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
                st.rerun()

        st.markdown("<br>" * 8, unsafe_allow_html=True)
        st.divider()
        if st.button("⬅️ Retour à l'accueil", use_container_width=True):
            st.session_state.entered = False
            st.rerun()

    # Contenu des onglets
    if st.session_state.page == "Calendar":
        st.header("📅 December 2026")
        st.info("Ici nous allons intégrer tes cartes d'examens (Maths, Physics, English), le bouton '+ Add exam', la grille du calendrier et le programme détaillé à droite (Étape 4).")

    elif st.session_state.page == "Modules":
        st.header("📚 All modules")
        st.info("Ici nous allons créer tes cartes de matières colorées et le bouton 'Charger un étudiant de démonstration' (Étape 2).")

    elif st.session_state.page == "Study session":
        st.header("⏱️ Study session")
        st.info("Ici nous allons créer le check-in énergie/stress et le générateur de quiz depuis tes cours (Étape 5).")

    elif st.session_state.page == "Settings":
        st.header("⚙️ Settings")
        st.info("Ici nous mettrons l'export/import JSON et le mode sombre/clair.")