"""
ResearchForge - Streamlit UI
Wraps the multi-agent research pipeline (agents.py) with a live,
stage-by-stage interface. Run with:

    streamlit run app.py
"""

import re
from datetime import datetime

import streamlit as st

from agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# --------------------------------------------------------------------------
# Page config
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="ResearchForge",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://api.fontshare.com/v2/css?f[]=clash-display@400,500,600,700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    :root {
        --bg:        #08090A;
        --panel:     #131518;
        --panel-2:   #191C20;
        --border:    #2A2E33;
        --border-soft: #202327;
        --text:      #F1EFEA;
        --muted:     #888D93;
        --copper:    #FF7A3D;
        --amber:     #FFB25E;
        --ok:        #5FD98A;
        --error:     #FF6B5E;
        --glow:      rgba(255, 122, 61, 0.55);
    }

    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
        color: var(--text);
    }

    .stApp {
        background:
            radial-gradient(ellipse 1000px 480px at 8% -8%, rgba(255,122,61,0.14), transparent 60%),
            radial-gradient(ellipse 800px 500px at 100% 10%, rgba(255,178,94,0.06), transparent 60%),
            var(--bg);
        background-attachment: fixed;
    }

    #MainMenu, footer, header {visibility: hidden;}
    .block-container {padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1180px;}

    .mono {
        font-family: 'IBM Plex Mono', monospace;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        font-size: 0.7rem;
        color: var(--copper);
    }

    /* ---------------- Nav ---------------- */
    .rf-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 1.1rem;
        margin-bottom: 2.6rem;
        border-bottom: 1px solid var(--border-soft);
    }
    .rf-nav-mark {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-family: 'Clash Display', sans-serif;
        font-weight: 600;
        font-size: 1.02rem;
        letter-spacing: -0.01em;
    }
    .rf-nav-tag {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: var(--muted);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 0.32rem 0.8rem;
    }

    /* ---------------- Hero ---------------- */
    .rf-hero {
        margin-bottom: 2.6rem;
    }
    .rf-eyebrow {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.72rem;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 0.9rem;
    }
    .rf-eyebrow b { color: var(--copper); font-weight: 500; }
    .rf-title {
        font-family: 'Clash Display', sans-serif;
        font-size: 4.6rem;
        font-weight: 600;
        letter-spacing: -0.03em;
        margin: 0 0 1.1rem 0;
        line-height: 0.98;
        color: #FAF8F5;
        max-width: 780px;
    }
    .rf-title span {
        color: var(--copper);
        text-shadow:
            0 0 18px var(--glow),
            0 0 46px rgba(255, 122, 61, 0.4),
            0 0 90px rgba(255, 122, 61, 0.22);
    }
    .rf-sub {
        color: var(--muted);
        font-size: 1.08rem;
        max-width: 560px;
        line-height: 1.6;
        font-weight: 400;
    }

    /* ---------------- Panels / labels ---------------- */
    .rf-panel {
        background: linear-gradient(180deg, var(--panel), var(--panel-2));
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.6rem 1.7rem;
        box-shadow: 0 20px 50px -25px rgba(0,0,0,0.6);
    }
    .rf-section-label {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: var(--copper);
        margin-bottom: 0.6rem;
        opacity: 0.9;
    }
    .rf-section-title {
        font-family: 'Clash Display', sans-serif;
        font-size: 1.7rem;
        font-weight: 600;
        letter-spacing: -0.01em;
        margin-bottom: 1.1rem;
        color: #FAF8F5;
    }

    /* ---------------- Command bar ---------------- */
    .rf-cmd-wrap { margin-bottom: 0.6rem; }
    .stTextInput>div>div>input {
        background: var(--panel-2);
        border: 1px solid var(--border);
        color: var(--text);
        border-radius: 10px;
        font-size: 1.05rem;
        padding: 0.85rem 1.1rem;
        height: 3.2rem;
    }
    .stTextInput>div>div>input:focus {
        border-color: var(--copper);
        box-shadow: 0 0 0 1px var(--copper), 0 0 24px rgba(255,122,61,0.2);
    }
    .stTextInput>div>div>input::placeholder { color: #5C6066; }

    div[data-testid="stTextInput"] label,
    div[data-testid="stTextArea"] label { display: none; }

    .rf-chip-label {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--muted);
        margin: 1.1rem 0 0.55rem 0;
    }

    .stButton>button {
        background: linear-gradient(135deg, var(--copper), var(--amber));
        color: #0B0C0D;
        border: none;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        border-radius: 9px;
        padding: 0.75rem 1.2rem;
        width: 100%;
        letter-spacing: 0.01em;
        box-shadow: 0 4px 24px -4px var(--glow);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        filter: brightness(1.1);
        box-shadow: 0 6px 32px -2px var(--glow);
        transform: translateY(-1px);
    }
    .stButton>button:disabled {
        background: var(--panel-2);
        color: var(--muted);
        box-shadow: none;
    }

    /* secondary (chip) buttons: smaller, ghost style */
    div[data-testid="column"] .stButton>button {
        background: var(--panel-2);
        color: var(--muted);
        border: 1px solid var(--border);
        font-weight: 500;
        font-size: 0.84rem;
        padding: 0.5rem 0.9rem;
        box-shadow: none;
    }
    div[data-testid="column"] .stButton>button:hover {
        border-color: #3A3E44;
        color: var(--text);
        transform: none;
        box-shadow: none;
    }

    /* ---------------- Pipeline stepper ---------------- */
    .rf-stepper {
        display: flex;
        align-items: flex-start;
        margin: 0.4rem 0 0.2rem 0;
    }
    .rf-step {
        flex: 1;
        text-align: left;
        position: relative;
        padding-right: 0.6rem;
    }
    .rf-step-line {
        height: 2px;
        background: var(--border);
        border-radius: 2px;
        margin-bottom: 0.9rem;
        position: relative;
        overflow: hidden;
    }
    .rf-step-line.done, .rf-step-line.active {
        background: linear-gradient(90deg, var(--copper), var(--amber));
        box-shadow: 0 0 12px var(--glow);
    }
    .rf-step-num {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        color: var(--muted);
        margin-bottom: 0.35rem;
    }
    .rf-step-num.active, .rf-step-num.done { color: var(--copper); }
    .rf-step-name {
        font-weight: 600;
        font-size: 0.98rem;
        margin-bottom: 0.3rem;
        color: var(--text);
    }
    .rf-step-desc {
        color: var(--muted);
        font-size: 0.8rem;
        line-height: 1.45;
        min-height: 2.4rem;
    }
    .rf-step-status {
        display: inline-block;
        margin-top: 0.55rem;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.62rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        padding: 0.18rem 0.55rem;
        border-radius: 20px;
        border: 1px solid var(--border);
        color: var(--muted);
    }
    .rf-step-status.active {
        color: #0B0C0D;
        background: linear-gradient(135deg, var(--copper), var(--amber));
        border-color: transparent;
        box-shadow: 0 0 14px var(--glow);
    }
    .rf-step-status.done  { color: var(--ok); border-color: rgba(95,217,138,0.4); }
    .rf-step-status.error { color: var(--error); border-color: rgba(255,107,94,0.4); }

    /* ---------------- Metadata strip ---------------- */
    .rf-meta-strip {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
        margin-bottom: 1.6rem;
    }
    .rf-meta-chip {
        background: var(--panel-2);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 0.55rem 0.9rem;
    }
    .rf-meta-chip .k {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.6rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 0.15rem;
    }
    .rf-meta-chip .v {
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--text);
    }

    div[data-testid="stExpander"] {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 10px;
    }

    .score-badge {
        display: inline-block;
        font-family: 'Clash Display', sans-serif;
        font-size: 1.7rem;
        font-weight: 600;
        color: var(--amber);
        background: var(--panel-2);
        border: 1px solid rgba(255,178,94,0.35);
        border-radius: 10px;
        padding: 0.55rem 1rem;
        text-shadow: 0 0 20px rgba(255,178,94,0.5);
        box-shadow: 0 0 24px rgba(255,178,94,0.12);
    }

    .rf-footer {
        text-align: center;
        color: var(--muted);
        font-size: 0.74rem;
        font-family: 'IBM Plex Mono', monospace;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-top: 3.2rem;
        padding-top: 1.5rem;
        border-top: 1px solid var(--border-soft);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------
STAGES = [
    {
        "key": "search",
        "num": "01",
        "name": "Search",
        "desc": "Gathers recent, reliable sources from the web.",
    },
    {
        "key": "reader",
        "num": "02",
        "name": "Read",
        "desc": "Scrapes the strongest source for deeper content.",
    },
    {
        "key": "writer",
        "num": "03",
        "name": "Write",
        "desc": "Drafts the full research report.",
    },
    {
        "key": "critic",
        "num": "04",
        "name": "Critique",
        "desc": "Reviews and scores the finished report.",
    },
]

EXAMPLE_TOPICS = [
    "LLM agents in 2026",
    "CRISPR gene editing",
    "Fusion energy progress",
]

# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""
if "result" not in st.session_state:
    st.session_state.result = None
if "running" not in st.session_state:
    st.session_state.running = False


def set_topic(topic: str) -> None:
    st.session_state.topic_input = topic


# --------------------------------------------------------------------------
# Nav
# --------------------------------------------------------------------------
st.markdown(
    """
    <div class="rf-nav">
        <div class="rf-nav-mark">ResearchForge</div>
        <div class="rf-nav-tag">Multi-Agent System</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Hero + command bar
# --------------------------------------------------------------------------
st.markdown(
    """
    <div class="rf-hero">
        <div class="rf-eyebrow">Search <b>&rarr;</b> Read <b>&rarr;</b> Write <b>&rarr;</b> Critique</div>
        <div class="rf-title">Give it a topic.<br>Get a <span>sourced report.</span></div>
        <div class="rf-sub">
            Four agents run in sequence on your own machine - one searches, one reads,
            one writes, one checks the work - and hand you a reviewed report with sources attached.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.text_input(
    "Research topic",
    key="topic_input",
    placeholder="Ask ResearchForge about anything - e.g. quantum computing breakthroughs in 2026",
    label_visibility="collapsed",
)

btn_col, _spacer = st.columns([0.28, 0.72])
with btn_col:
    run_clicked = st.button("Run Research Pipeline", disabled=st.session_state.running)

st.markdown('<div class="rf-chip-label">Try one of these</div>', unsafe_allow_html=True)
chip_cols = st.columns([1, 1, 1, 3])
for col, topic in zip(chip_cols[:3], EXAMPLE_TOPICS):
    with col:
        st.button(topic, key=f"chip_{topic}", on_click=set_topic, args=(topic,))

# --------------------------------------------------------------------------
# Pipeline stepper
# --------------------------------------------------------------------------
st.markdown("<div style='height: 2.4rem;'></div>", unsafe_allow_html=True)
st.markdown('<div class="rf-section-label">Pipeline</div>', unsafe_allow_html=True)

step_cols = st.columns(len(STAGES))
stage_placeholders = {}
for col, stage in zip(step_cols, STAGES):
    with col:
        stage_placeholders[stage["key"]] = st.empty()


def render_stage(key: str, status: str) -> None:
    """status: waiting | active | done | error"""
    stage = next(s for s in STAGES if s["key"] == key)
    css_class = "" if status == "waiting" else status
    line_class = "active" if status in ("active", "done") else ""
    stage_placeholders[key].markdown(
        f"""
        <div class="rf-step">
            <div class="rf-step-line {line_class}"></div>
            <div class="rf-step-num {css_class}">{stage['num']}</div>
            <div class="rf-step-name">{stage['name']}</div>
            <div class="rf-step-desc">{stage['desc']}</div>
            <div class="rf-step-status {css_class}">{status}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


for stage in STAGES:
    render_stage(stage["key"], "waiting")

# --------------------------------------------------------------------------
# Pipeline execution
# --------------------------------------------------------------------------
def run_pipeline(topic: str) -> dict:
    state = {}

    render_stage("search", "active")
    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
    )
    state["search_results"] = search_result["messages"][-1].content
    render_stage("search", "done")

    render_stage("reader", "active")
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_results'][:800]}",
                )
            ]
        }
    )
    state["scraped_content"] = reader_result["messages"][-1].content
    render_stage("reader", "done")

    render_stage("writer", "active")
    research_combined = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
    )
    report = writer_chain.invoke({"topic": topic, "research": research_combined})
    state["report"] = report if isinstance(report, str) else getattr(report, "content", str(report))
    render_stage("writer", "done")

    render_stage("critic", "active")
    feedback = critic_chain.invoke({"report": state["report"]})
    state["feedback"] = feedback if isinstance(feedback, str) else getattr(feedback, "content", str(feedback))
    render_stage("critic", "done")

    state["topic"] = topic
    state["generated_at"] = datetime.now().strftime("%b %d, %H:%M")
    return state


if run_clicked:
    topic = st.session_state.topic_input.strip()
    if not topic:
        st.warning("Enter a research topic before running the pipeline.")
    else:
        st.session_state.running = True
        st.session_state.result = None
        try:
            st.session_state.result = run_pipeline(topic)
        except Exception as exc:
            st.error(f"Pipeline failed: {exc}")
        finally:
            st.session_state.running = False

# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
result = st.session_state.result

if result:
    word_count = len(result["report"].split())
    source_count = len(re.findall(r"https?://", result["scraped_content"])) or len(
        re.findall(r"https?://", result["search_results"])
    )
    score_match = re.search(r"(\d{1,2})\s*/\s*10", result["feedback"])

    st.markdown("<div style='height: 2.8rem;'></div>", unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="rf-meta-strip">
            <div class="rf-meta-chip"><div class="k">Topic</div><div class="v">{result['topic']}</div></div>
            <div class="rf-meta-chip"><div class="k">Generated</div><div class="v">{result['generated_at']}</div></div>
            <div class="rf-meta-chip"><div class="k">Length</div><div class="v">{word_count} words</div></div>
            {f'<div class="rf-meta-chip"><div class="k">Critic score</div><div class="v">{score_match.group(1)}/10</div></div>' if score_match else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )

    report_col, feedback_col = st.columns([1.55, 1], gap="large")

    with report_col:
        st.markdown('<div class="rf-section-title">Final Report</div>', unsafe_allow_html=True)
        with st.container(border=False):
            st.markdown('<div class="rf-panel">', unsafe_allow_html=True)
            st.markdown(result["report"])
            st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            "Download Report (.md)",
            data=result["report"],
            file_name=f"researchforge_{re.sub(r'[^a-z0-9]+', '_', result['topic'].lower()).strip('_')}.md",
            mime="text/markdown",
        )

    with feedback_col:
        st.markdown('<div class="rf-section-title">Critic Review</div>', unsafe_allow_html=True)
        if score_match:
            st.markdown(
                f'<div class="score-badge">{score_match.group(1)}/10</div>',
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
        st.markdown(f'<div class="rf-panel">{result["feedback"]}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height: 1.8rem;'></div>", unsafe_allow_html=True)
    with st.expander("Research trail - raw search results and scraped content"):
        st.markdown("**Search results**")
        st.text(result["search_results"])
        st.markdown("---")
        st.markdown("**Scraped content**")
        st.text(result["scraped_content"])

st.markdown(
    """
    <div class="rf-footer">ResearchForge · Local multi-agent research pipeline</div>
    """,
    unsafe_allow_html=True,
)