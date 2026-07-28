import streamlit as st
import time
import re
from Agent import analyze_competitor, analyze_multiple_competitors, start_analysis_chat, continue_analysis_chat
from report import generate_report

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AI Competitor Analysis Tool",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed"
)

STEPS = ["Setup", "Analyzing", "Results", "Chat", "Export"]

# ============================================================
# CUSTOM CSS — warm charcoal + amber/teal, no purple
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=Source+Sans+3:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; }
    h1, h2, h3, h4 { font-family: 'Sora', sans-serif; }

    :root {
        --bg: #14120F;
        --surface: #1D1A16;
        --surface-hi: #262119;
        --border: #3A3228;
        --primary-a: #F59E0B;
        --primary-b: #FB923C;
        --secondary: #14B8A6;
        --success: #4ADE80;
        --warning: #FBBF24;
        --error: #FB7185;
        --text: #F5EFE6;
        --text-muted: #A79C8C;
    }

    .stApp { background-color: var(--bg); color: var(--text); }

    /* ---------- HEADER (left-aligned banner, not centered box) ---------- */
    .hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 2px solid var(--border);
        padding: 1rem 0 1.2rem 0;
        margin-bottom: 1.2rem;
    }
    .hero-title { font-size: 1.9rem; font-weight: 800; margin: 0; color: var(--text); }
    .hero-title span {
        background: linear-gradient(120deg, var(--primary-a), var(--primary-b));
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero-sub { color: var(--text-muted); font-size: 0.9rem; margin-top: 0.2rem; }
    .hero-badge {
        background: var(--surface-hi);
        border: 1px solid var(--border);
        color: var(--secondary);
        padding: 0.4rem 0.9rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        white-space: nowrap;
    }

    /* ---------- STEPPER — thin progress rail with dots (not circles+cards) ---------- */
    .rail-wrap { margin-bottom: 1.6rem; }
    .rail { position: relative; height: 4px; background: var(--border); border-radius: 4px; margin: 0 10px; }
    .rail-fill { position: absolute; top:0; left:0; height: 4px; border-radius: 4px;
        background: linear-gradient(90deg, var(--primary-a), var(--primary-b)); }
    .rail-dots { display: flex; justify-content: space-between; margin-top: -8px; padding: 0 2px; }
    .rail-dot { display: flex; flex-direction: column; align-items: center; }
    .dot { width: 14px; height: 14px; border-radius: 50%; background: var(--bg); border: 3px solid var(--border); }
    .dot.done { border-color: var(--secondary); background: var(--secondary); }
    .dot.now { border-color: var(--primary-a); background: var(--primary-a); box-shadow: 0 0 0 5px rgba(245,158,11,0.18); }
    .rail-label { font-size: 0.72rem; color: var(--text-muted); margin-top: 0.35rem; }
    .rail-label.now { color: var(--primary-a); font-weight: 700; }
    .rail-label.done { color: var(--secondary); }

    /* ---------- SETUP GRID CARD (main area, not sidebar) ---------- */
    .setup-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.8rem 2rem;
        margin-bottom: 1.4rem;
    }
    .setup-card h4 { margin-top: 0; color: var(--primary-a); }
    .slot-label { font-size: 0.78rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: -0.4rem; }

    /* ---------- FEATURE / INFO CARDS ---------- */
    .info-tile {
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 3px solid var(--secondary);
        border-radius: 10px;
        padding: 1.1rem 1.3rem;
        height: 100%;
    }
    .info-tile h4 { margin: 0 0 0.4rem 0; font-size: 1rem; }
    .info-tile p { color: var(--text-muted); font-size: 0.87rem; margin: 0; }

    /* ---------- COMPETITOR RESULT CARD ---------- */
    .result-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.3rem 1.4rem;
        margin-bottom: 0.9rem;
    }
    .result-name { font-weight: 700; font-size: 1.05rem; color: var(--primary-a); }
    .result-snippet { color: var(--text-muted); font-size: 0.87rem; margin: 0.5rem 0 0.7rem 0; line-height: 1.5; }
    .tag {
        display: inline-block; background: var(--surface-hi); border: 1px solid var(--border);
        color: var(--secondary); border-radius: 6px; padding: 0.15rem 0.55rem;
        font-size: 0.72rem; margin-right: 0.4rem; font-weight: 600;
    }

    /* ---------- STATUS / PROGRESS RING ---------- */
    .progress-ring-wrap { display: flex; align-items: center; gap: 1rem; margin-bottom: 0.6rem; }
    .ring-pct { font-family: 'Sora', sans-serif; font-size: 1.4rem; font-weight: 800; color: var(--primary-a); }
    .status-line { color: var(--text-muted); font-size: 0.88rem; }
    .status-line strong { color: var(--text); }

    /* ---------- ERROR BANNER ---------- */
    .error-banner {
        background: rgba(251,113,133,0.08);
        border: 1px solid rgba(251,113,133,0.4);
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        margin: 0.5rem 0;
    }
    .error-banner .title { color: var(--error); font-weight: 700; }
    .error-banner .msg { color: var(--text-muted); font-size: 0.85rem; margin-top: 0.15rem; }

    /* ---------- CHAT BUBBLES ---------- */
    .bubble-user {
        background: var(--surface-hi); border-radius: 14px 14px 2px 14px;
        padding: 0.85rem 1.1rem; margin: 0.4rem 0; margin-left: 18%;
    }
    .bubble-ai {
        background: var(--surface); border: 1px solid var(--secondary);
        border-radius: 14px 14px 14px 2px; padding: 0.85rem 1.1rem; margin: 0.4rem 0; margin-right: 18%;
    }

    /* ---------- PILL NAV (segmented control via radio) ---------- */
    div[role="radiogroup"] { gap: 0.4rem; }
    div[role="radiogroup"] label {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 999px !important;
        padding: 0.35rem 1.1rem !important;
    }

    /* ---------- WIDGETS ---------- */
    .stTextInput > div > div > input, .stTextArea textarea {
        background-color: var(--surface-hi) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }
    .stButton > button {
        background: linear-gradient(120deg, var(--primary-a), var(--primary-b));
        color: #1a1200;
        border: none; border-radius: 10px; font-weight: 700;
    }
    .stButton > button[kind="secondary"] {
        background: var(--surface-hi); color: var(--text-muted); border: 1px solid var(--border);
    }
    hr { border-color: var(--border); }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE
# ============================================================
_defaults = {
    "analysis_done": False,
    "analyzing_now": False,
    "analysis_results": {},
    "failed_competitors": {},
    "retry_queue": [],
    "chat_history": [],
    "our_company": "",
    "competitors_list": ["", "", "", ""],
    "analysis_context": "",
    "section": "Results",
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ============================================================
# HELPERS
# ============================================================
def current_step_index():
    if st.session_state.analyzing_now:
        return 1
    if not st.session_state.analysis_done:
        return 0
    return {"Results": 2, "Chat": 3, "Export": 4}[st.session_state.section]


def render_rail():
    idx = current_step_index()
    pct = idx / (len(STEPS) - 1) * 100
    st.markdown('<div class="rail-wrap">', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="rail"><div class="rail-fill" style="width:{pct}%;"></div></div>
    """, unsafe_allow_html=True)

    dots_html = '<div class="rail-dots">'
    for i, label in enumerate(STEPS):
        if i < idx:
            dot_cls, lbl_cls = "dot done", "rail-label done"
        elif i == idx:
            dot_cls, lbl_cls = "dot now", "rail-label now"
        else:
            dot_cls, lbl_cls = "dot", "rail-label"
        dots_html += f'<div class="rail-dot"><div class="{dot_cls}"></div><div class="{lbl_cls}">{label}</div></div>'
    dots_html += "</div>"
    st.markdown(dots_html, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def extract_snippet(text, n_words=26):
    if not text:
        return "No summary available."
    clean = re.sub(r"[#*_>-]", "", text).strip()
    clean = re.sub(r"\s+", " ", clean)
    words = clean.split(" ")
    return " ".join(words[:n_words]) + ("…" if len(words) > n_words else "")


def count_bullets(text):
    return len(re.findall(r"^\s*[-•*]\s+", text, flags=re.MULTILINE)) if text else 0


def render_error_banner(name, msg, key_suffix):
    st.markdown(f"""
    <div class="error-banner">
        <div class="title">⚠ {name} failed</div>
        <div class="msg">{msg}</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button(f"Retry {name}", key=f"retry_{key_suffix}"):
        st.session_state.retry_queue.append(name)
        st.session_state.failed_competitors.pop(name, None)
        st.session_state.analyzing_now = True
        st.rerun()


def run_analysis(names):
    total = len(names)
    ring_slot = st.empty()
    for i, competitor in enumerate(names):
        pct = int((i / total) * 100)
        with ring_slot.container():
            st.markdown(f"""
            <div class="progress-ring-wrap">
                <div class="ring-pct">{pct}%</div>
                <div class="status-line">Researching <strong>{competitor}</strong> ({i + 1}/{total})<br>
                Multiple tool calls run per competitor — this can take up to a minute.</div>
            </div>
            """, unsafe_allow_html=True)
        with st.spinner(f"Working on {competitor}..."):
            try:
                result = analyze_competitor(competitor, st.session_state.our_company)
                st.session_state.analysis_results[competitor] = result
                st.session_state.failed_competitors.pop(competitor, None)
            except Exception as e:
                st.session_state.failed_competitors[competitor] = str(e)

    ring_slot.markdown("""
    <div class="progress-ring-wrap"><div class="ring-pct">100%</div>
    <div class="status-line">Done.</div></div>
    """, unsafe_allow_html=True)

    context = f"Company being analyzed against: {st.session_state.our_company}\n\n"
    for comp, analysis in st.session_state.analysis_results.items():
        context += f"=== {comp} Analysis ===\n{analysis}\n\n"
    st.session_state.analysis_context = context
    st.session_state.analyzing_now = False
    st.session_state.analysis_done = True


# ============================================================
# HERO HEADER
# ============================================================
st.markdown(f"""
<div class="hero">
    <div>
        <div class="hero-title">🧭 <span>Competitor</span> Intelligence</div>
        <div class="hero-sub">Agent-driven research · live progress · exportable reporting</div>
    </div>
    <div class="hero-badge">{len(st.session_state.analysis_results)} analyzed</div>
</div>
""", unsafe_allow_html=True)

render_rail()

# ============================================================
# SIDEBAR — slim status/actions only
# ============================================================
with st.sidebar:
    st.markdown("#### Status")
    if st.session_state.analysis_done:
        st.success(f"{len(st.session_state.analysis_results)} succeeded")
        if st.session_state.failed_competitors:
            st.error(f"{len(st.session_state.failed_competitors)} failed")
        if st.button("Start a new analysis", use_container_width=True):
            for k, v in _defaults.items():
                st.session_state[k] = v
            st.rerun()
    else:
        st.caption("Fill in the setup card in the main panel to begin.")

# ============================================================
# MAIN FLOW
# ============================================================
if st.session_state.analyzing_now:
    st.markdown("#### Analysis in progress")
    if st.session_state.retry_queue:
        targets = st.session_state.retry_queue
        st.session_state.retry_queue = []
    else:
        targets = [c for c in st.session_state.competitors_list if c.strip()]
    run_analysis(targets)
    time.sleep(0.8)
    st.rerun()

elif not st.session_state.analysis_done:
    # ---------------- SETUP CARD (main area, 2x2 grid) ----------------
    st.markdown('<div class="setup-card">', unsafe_allow_html=True)
    st.markdown("#### Set up your analysis")

    top1, top2 = st.columns(2)
    with top1:
        st.markdown('<div class="slot-label">Your company</div>', unsafe_allow_html=True)
        our_company = st.text_input("company", placeholder="e.g. Swiggy", label_visibility="collapsed")
        st.session_state.our_company = our_company
    with top2:
        st.markdown('<div class="slot-label">Description</div>', unsafe_allow_html=True)
        our_description = st.text_input("desc", placeholder="Food delivery & quick commerce in India", label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="slot-label">Competitors (up to 4)</div>', unsafe_allow_html=True)

    g1, g2 = st.columns(2)
    g3, g4 = st.columns(2)
    slots = [g1, g2, g3, g4]
    for i, col in enumerate(slots):
        with col:
            st.session_state.competitors_list[i] = st.text_input(
                f"competitor_{i}",
                value=st.session_state.competitors_list[i],
                placeholder=f"Competitor {i + 1}",
                label_visibility="collapsed",
            )

    st.markdown("</div>", unsafe_allow_html=True)

    active_competitors = [c for c in st.session_state.competitors_list if c.strip()]
    analyze_button = st.button(
        "Start Analysis →",
        disabled=not (st.session_state.our_company and active_competitors)
    )

    st.markdown("<br>", unsafe_allow_html=True)
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("""
        <div class="info-tile"><h4>Deep Research</h4>
        <p>Agents pull live web data on products, pricing, and reviews.</p></div>
        """, unsafe_allow_html=True)
    with t2:
        st.markdown("""
        <div class="info-tile"><h4>Ask Follow-ups</h4>
        <p>Chat through the results — comparisons, threats, recommendations.</p></div>
        """, unsafe_allow_html=True)
    with t3:
        st.markdown("""
        <div class="info-tile"><h4>Export PDF</h4>
        <p>One-click report with SWOT and strategic takeaways.</p></div>
        """, unsafe_allow_html=True)

    if analyze_button and st.session_state.our_company and active_competitors:
        st.session_state.competitors_list = active_competitors
        st.session_state.analyzing_now = True
        st.session_state.analysis_results = {}
        st.session_state.failed_competitors = {}
        st.rerun()

else:
    # ============================================================
    # PILL NAV (segmented control)
    # ============================================================
    st.session_state.section = st.radio(
        "section", ["Results", "Chat", "Export"],
        horizontal=True, label_visibility="collapsed",
        index=["Results", "Chat", "Export"].index(st.session_state.section),
    )
    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- RESULTS ----------------
    if st.session_state.section == "Results":
        st.markdown(f"#### Results for **{st.session_state.our_company}**")

        if st.session_state.analysis_results:
            cols = st.columns(len(st.session_state.analysis_results))
            for col, (name, analysis) in zip(cols, st.session_state.analysis_results.items()):
                with col:
                    st.markdown(f"""
                    <div class="result-card">
                        <div class="result-name">{name}</div>
                        <div class="result-snippet">{extract_snippet(analysis, 20)}</div>
                        <span class="tag">{count_bullets(analysis)} points</span>
                        <span class="tag">{len(analysis.split())} words</span>
                    </div>
                    """, unsafe_allow_html=True)

        if st.session_state.failed_competitors:
            st.markdown("#### Needs attention")
            for name, err in st.session_state.failed_competitors.items():
                render_error_banner(name, err, key_suffix=name)

        st.markdown("---")
        st.markdown("#### Full write-ups")
        for name, analysis in st.session_state.analysis_results.items():
            with st.expander(name):
                st.markdown(analysis)

    # ---------------- CHAT ----------------
    elif st.session_state.section == "Chat":
        st.markdown("#### Ask about the analysis")

        examples = [
            "Which competitor has the best pricing?",
            "What are the biggest threats?",
            "Who should I worry about most?",
            "Compare all competitors side by side",
            "What are the key opportunities?",
            "Give me strategic recommendations",
        ]
        cols = st.columns(3)
        for i, q in enumerate(examples):
            with cols[i % 3]:
                if st.button(q, key=f"ex_{i}", use_container_width=True):
                    with st.spinner("Thinking..."):
                        if not st.session_state.chat_history:
                            start_analysis_chat(
                                analysis_context=st.session_state.analysis_context,
                                first_question=q,
                                chat_history=st.session_state.chat_history,
                            )
                        else:
                            continue_analysis_chat(question=q, chat_history=st.session_state.chat_history)
                    st.rerun()

        st.markdown("---")
        for m in st.session_state.chat_history:
            cls = "bubble-user" if m["role"] == "user" else "bubble-ai"
            who = "You" if m["role"] == "user" else "AI Analyst"
            st.markdown(f'<div class="{cls}"><strong>{who}:</strong><br>{m["content"]}</div>', unsafe_allow_html=True)

        q = st.text_input("ask", placeholder="Ask a question...", label_visibility="collapsed")
        c1, c2 = st.columns([4, 1])
        with c2:
            send = st.button("Send", use_container_width=True)
        if send and q:
            with st.spinner("Thinking..."):
                if not st.session_state.chat_history:
                    start_analysis_chat(
                        analysis_context=st.session_state.analysis_context,
                        first_question=q,
                        chat_history=st.session_state.chat_history,
                    )
                else:
                    continue_analysis_chat(question=q, chat_history=st.session_state.chat_history)
            st.rerun()

        if st.session_state.chat_history and st.button("Clear chat"):
            st.session_state.chat_history = []
            st.rerun()

    # ---------------- EXPORT ----------------
    elif st.session_state.section == "Export":
        st.markdown("#### Export report")
        st.markdown("""
        <div class="result-card">
        Includes: executive summary, per-competitor analysis, strengths & weaknesses,
        strategic recommendations, and the full chat transcript (if any).
        </div>
        """, unsafe_allow_html=True)

        if st.button("Generate PDF Report"):
            with st.spinner("Generating..."):
                try:
                    pdf_bytes = generate_report(
                        our_company=st.session_state.our_company,
                        analysis_results=st.session_state.analysis_results,
                        chat_history=st.session_state.chat_history,
                    )
                    st.download_button(
                        "Download PDF",
                        data=pdf_bytes,
                        file_name=f"{st.session_state.our_company}_competitor_analysis.pdf",
                        mime="application/pdf",
                    )
                    st.success("Report ready.")
                except Exception as e:
                    render_error_banner(
                        "PDF generation",
                        f"{str(e)} — check fpdf2 is installed (`pip install fpdf2`).",
                        key_suffix="pdf",
                    )