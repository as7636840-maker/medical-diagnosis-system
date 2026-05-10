# ============================================================
# MEDICAL EXPERT SYSTEM — STREAMLIT WEB APP
# ============================================================

import streamlit as st
from knowledge_base import SYMPTOMS, DISEASES, RISK_COLORS, RISK_BG
from inference_engine import InferenceEngine

# ── Page config (must be first Streamlit call)
st.set_page_config(
    page_title="Medical Expert System",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS
st.markdown("""
<style>
/* ── Global */
html, body, [class*="css"] { font-family: 'Segoe UI', sans-serif; }

/* ── Sidebar */
section[data-testid="stSidebar"] {
    background: #F9FAFB;
    border-right: 1px solid #E5E7EB;
}
section[data-testid="stSidebar"] > div { padding-top: 1rem; }

/* ── Header banner */
.header-banner {
    background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%);
    border-radius: 12px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    color: white;
}
.header-banner h1 { color: white; font-size: 1.8rem; margin: 0; }
.header-banner p  { color: #BFDBFE; margin: 4px 0 0; font-size: 0.95rem; }

/* ── Risk badges */
.badge-CRITICAL { background:#FCEBEB; color:#A32D2D; padding:3px 12px; border-radius:99px; font-size:12px; font-weight:600; }
.badge-HIGH     { background:#FAEEDA; color:#854F0B; padding:3px 12px; border-radius:99px; font-size:12px; font-weight:600; }
.badge-MEDIUM   { background:#EAF3DE; color:#3B6D11; padding:3px 12px; border-radius:99px; font-size:12px; font-weight:600; }
.badge-LOW      { background:#E1F5EE; color:#0F6E56; padding:3px 12px; border-radius:99px; font-size:12px; font-weight:600; }

/* ── Result card */
.result-card {
    background: white;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}
.result-card.critical { border-left: 4px solid #E24B4A; }
.result-card.high     { border-left: 4px solid #D85A30; }
.result-card.medium   { border-left: 4px solid #BA7517; }
.result-card.low      { border-left: 4px solid #1D9E75; }

/* ── Symptom chip */
.sym-chip {
    display: inline-block;
    background: #DBEAFE;
    color: #1E40AF;
    border-radius: 99px;
    padding: 3px 12px;
    font-size: 12px;
    font-weight: 500;
    margin: 2px 3px;
}

/* ── Advice box */
.advice-box {
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 14px;
    line-height: 1.7;
    margin-top: 10px;
}
.advice-normal   { background:#EFF6FF; color:#1E3A5F; border-left:3px solid #378ADD; }
.advice-critical { background:#FEF2F2; color:#7F1D1D; border-left:3px solid #E24B4A; }

/* ── Info row */
.info-row {
    background: #EFF6FF;
    border-radius: 8px;
    padding: 10px 16px;
    margin-bottom: 1rem;
    font-size: 14px;
    color: #1E40AF;
}

/* ── Test pill */
.test-pill {
    display: inline-block;
    background: #F3F4F6;
    border: 1px solid #E5E7EB;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 12px;
    color: #374151;
    margin: 2px 3px;
}

/* ── Disclaimer */
.disclaimer {
    background: #FFF7ED;
    border-left: 3px solid #F59E0B;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
    font-size: 13px;
    color: #78350F;
    margin-top: 2rem;
}

/* ── Probability bar */
.prob-row { display:flex; align-items:center; gap:10px; margin: 8px 0; }
.prob-label { font-size:13px; color:#6B7280; width:90px; flex-shrink:0; }
.prob-bar-bg { flex:1; height:8px; background:#E5E7EB; border-radius:4px; overflow:hidden; }
.prob-bar-fill { height:8px; border-radius:4px; }
.prob-pct { font-size:13px; color:#374151; min-width:36px; text-align:right; flex-shrink:0; }

/* ── Section label */
.sec-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #9CA3AF;
    font-weight: 600;
    margin-bottom: 8px;
}

/* ── Hide Streamlit branding */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Initialise engine in session state
if "engine" not in st.session_state:
    st.session_state.engine = InferenceEngine()
if "results" not in st.session_state:
    st.session_state.results = []
if "detected_syms" not in st.session_state:
    st.session_state.detected_syms = set()


# ============================================================
# SIDEBAR — patient input
# ============================================================
with st.sidebar:
    st.markdown("### 🩺 Patient Information")
    st.markdown("---")

    patient_name = st.text_input("Patient Name", placeholder="Full name")
    col1, col2  = st.columns(2)
    with col1:
        patient_age = st.number_input("Age", min_value=0, max_value=120, value=0, step=1)
    with col2:
        patient_gender = st.selectbox("Gender", ["", "Male", "Female", "Other"])

    patient_duration = st.selectbox(
        "Symptom Duration",
        ["", "Less than 3 days", "3–14 days", "More than 2 weeks"]
    )

    st.markdown("---")
    st.markdown("### ✏️ Describe Symptoms")
    free_text = st.text_area(
        "Free text (optional)",
        placeholder="e.g. I have a high fever and severe chest pain since yesterday…",
        height=90,
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### ☑️ Quick Symptom Selector")
    st.caption("Toggle all that apply")

    selected_syms = set()
    sym_list = list(SYMPTOMS.items())

    # Render checkboxes in 2 columns
    col_a, col_b = st.columns(2)
    for i, (key, (label, desc, _)) in enumerate(sym_list):
        col = col_a if i % 2 == 0 else col_b
        with col:
            if st.checkbox(label, key=f"sym_{key}", help=desc):
                selected_syms.add(key)

    st.markdown("---")

    analyze_btn = st.button("🔍  Analyze", use_container_width=True, type="primary")
    reset_btn   = st.button("↺  Reset",   use_container_width=True)


# ============================================================
# RESET
# ============================================================
if reset_btn:
    st.session_state.results      = []
    st.session_state.detected_syms = set()
    st.rerun()


# ============================================================
# ANALYSIS
# ============================================================
if analyze_btn:
    if not patient_name.strip():
        st.sidebar.error("⚠ Please enter the patient's name.")
    else:
        engine    = st.session_state.engine
        text_syms = engine.extract_symptoms_from_text(free_text)
        all_syms  = selected_syms | text_syms

        if not all_syms:
            st.sidebar.warning("Please select or describe at least one symptom.")
        else:
            engine.receive_facts(list(all_syms))
            engine.run()
            st.session_state.results       = engine.get_results(top_n=3)
            st.session_state.detected_syms = all_syms
            st.session_state.patient       = {
                "name":     patient_name.strip(),
                "age":      patient_age,
                "gender":   patient_gender,
                "duration": patient_duration,
            }


# ============================================================
# MAIN PANEL
# ============================================================

# ── Header
st.markdown("""
<div class="header-banner">
  <h1>🩺 Medical Diagnosis Expert System</h1>
  <p>AI-powered clinical decision support — forward-chaining inference engine</p>
</div>
""", unsafe_allow_html=True)


results = st.session_state.results

# ── Placeholder
if not results:
    st.info("👈  Fill in patient details and symptoms in the sidebar, then press **Analyze**.")

    # ── Feature cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### 🧠 Expert Knowledge Base")
        st.markdown("12 medical conditions encoded as production rules with clinical weights, thresholds, and risk levels.")
    with c2:
        st.markdown("#### ⚙️ Forward-Chaining Engine")
        st.markdown("Symptoms fire matching rules automatically. Scores are normalised to % probabilities and ranked.")
    with c3:
        st.markdown("#### 💡 Explainable AI")
        st.markdown("Every diagnosis shows exactly which symptoms contributed and by how much — full transparency.")

    st.markdown("---")
    st.markdown("#### Conditions covered")
    conditions = [
        ("Common Cold","LOW"), ("Influenza","MEDIUM"), ("COVID-19","HIGH"),
        ("Bronchitis","MEDIUM"), ("Pneumonia","HIGH"), ("Severe Pneumonia","CRITICAL"),
        ("Asthma Attack","CRITICAL"), ("Heart Attack (MI)","CRITICAL"),
        ("Gastroenteritis","MEDIUM"), ("Migraine","LOW"),
        ("Tonsillitis","MEDIUM"), ("Allergic Rhinitis","LOW"),
    ]
    cols = st.columns(4)
    for i, (name, risk) in enumerate(conditions):
        with cols[i % 4]:
            st.markdown(f'<span class="badge-{risk}">{risk}</span> {name}', unsafe_allow_html=True)
            st.markdown("")

else:
    # ── Patient info banner
    pt   = st.session_state.patient
    info = f"👤 &nbsp;<strong>{pt['name']}</strong>"
    if pt["age"]:      info += f" &nbsp;|&nbsp; Age: {pt['age']}"
    if pt["gender"]:   info += f" &nbsp;|&nbsp; {pt['gender']}"
    if pt["duration"]: info += f" &nbsp;|&nbsp; {pt['duration']}"
    st.markdown(f'<div class="info-row">{info}</div>', unsafe_allow_html=True)

    # ── Detected symptoms chips
    st.markdown('<p class="sec-label">Detected Symptoms</p>', unsafe_allow_html=True)
    chips = "".join(
        f'<span class="sym-chip">{SYMPTOMS[k][0]}</span>'
        for k in st.session_state.detected_syms
        if k in SYMPTOMS
    )
    st.markdown(chips, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Results
    st.markdown('<p class="sec-label">Differential Diagnosis</p>', unsafe_allow_html=True)

    bar_colors = ["#1D9E75", "#378ADD", "#888780"]

    for i, r in enumerate(results):
        risk     = r["risk"]
        prob     = r["probability"]
        is_crit  = risk == "CRITICAL"
        bar_col  = bar_colors[i] if i < len(bar_colors) else "#888"
        card_cls = risk.lower()

        st.markdown(f"""
        <div class="result-card {card_cls}">
          <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">
            <div style="display:flex; align-items:center; gap:10px;">
              <span style="font-size:13px; color:#9CA3AF; font-weight:600;">#{i+1}</span>
              <span style="font-size:17px; font-weight:600; color:#1F2937;">{r['label']}</span>
            </div>
            <span class="badge-{risk}">{risk}</span>
          </div>
          <p style="font-size:13px; color:#6B7280; margin:0 0 10px;">{r['description']}</p>
          <div class="prob-row">
            <span class="prob-label">Probability</span>
            <div class="prob-bar-bg">
              <div class="prob-bar-fill" style="width:{prob}%; background:{bar_col};"></div>
            </div>
            <span class="prob-pct">{prob}%</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Expander for full details
        with st.expander(f"📋 Details — {r['label']}"):
            col_left, col_right = st.columns([1, 1])

            with col_left:
                st.markdown("**Matched symptoms**")
                if r.get("matched_symptoms"):
                    chips2 = "".join(
                        f'<span class="sym-chip">{s}</span>'
                        for s in r["matched_symptoms"]
                    )
                    st.markdown(chips2, unsafe_allow_html=True)
                else:
                    st.caption("None listed")

                st.markdown("<br>**Recommended tests**", unsafe_allow_html=True)
                tests_html = "".join(
                    f'<span class="test-pill">🔬 {t}</span>'
                    for t in r["tests"]
                )
                st.markdown(tests_html, unsafe_allow_html=True)

            with col_right:
                st.markdown("**Clinical advice**")
                advice_cls = "advice-critical" if is_crit else "advice-normal"
                icon       = "🚨" if is_crit else "💡"
                st.markdown(
                    f'<div class="advice-box {advice_cls}">{icon} {r["advice"]}</div>',
                    unsafe_allow_html=True
                )

            # ── Explanation / XAI
            st.markdown("---")
            st.markdown("**Explanation (why this diagnosis?)**")
            engine = st.session_state.engine
            st.code(engine.explain(r["id"]), language=None)

    # ── Disclaimer
    st.markdown("""
    <div class="disclaimer">
      ⚠ <strong>Disclaimer:</strong> This system is for informational and educational purposes only.
      It does not constitute a medical diagnosis. Always consult a qualified healthcare professional
      before making any medical decisions.
    </div>
    """, unsafe_allow_html=True)
