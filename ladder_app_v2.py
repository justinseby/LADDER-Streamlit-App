"""
LADDER · Gene Set Annotator
Literature-Assisted Dual-annotation and Documentation & Evidence-based Reasoning
Live PubMed Validation
"""
from datetime import date
import streamlit as st
import os, re, time, requests, json
import pandas as pd
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
from rapidfuzz import process as fuzz_process
import gseapy as gp
import html as _html

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LADDER · Gene Set Annotator",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Design System ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Source+Sans+3:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300;1,9..40,400&family=JetBrains+Mono:wght@300;400;500&display=swap');

:root {
    --bg:       #fcfbf9;
    --surface:  #ffffff;
    --surface2: #f8f7f5;
    --surface3: #ebe8e3;
    --border:   #e9e6e1;
    --border2:  #d6d2cb;
    --ink:      #0d0d0d;
    --text:     #1a1a2e;
    --sub:      #343a40;
    --muted:    #495057;
    --faint:    #868e96;
    --accent:   #c92a2a;
    --accent2:  #1864ab;
    --green:    #2b8a3e;
    --amber:    #e67700;
    --rule:     #ebe8e3;
}

html, body { background: #fcfbf9 !important; color: #1a1a2e !important; }
.stApp, .stApp > div, .block-container, .block-container > div { background: #fcfbf9 !important; }

p, span, div, li, label, h1, h2, h3, h4, h5, h6,
td, th, caption, figcaption, summary, legend, small { color: #1a1a2e !important; }

.stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4,
.stMarkdown strong, .stMarkdown em, .stMarkdown a { color: #1a1a2e !important; }

[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * { color: #1a1a2e !important; }

.stTextInput label, .stTextArea label, .stSelectbox label,
.stMultiSelect label, .stSlider label, .stCheckbox label,
.stRadio label, .stNumberInput label,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] * { color: #1a1a2e !important; }

section[data-testid="stSidebar"],
section[data-testid="stSidebar"] *,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #1a1a2e !important;
    background: #f8f7f5 !important;
}
section[data-testid="stSidebar"] { border-right: 1px solid var(--border) !important; }

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary *,
div[data-testid="stExpander"] p,
div[data-testid="stExpander"] span { color: #1a1a2e !important; }

.stTabs [data-baseweb="tab"] { color: #495057 !important; }
.stTabs [aria-selected="true"] { color: #0d0d0d !important; font-weight: 600 !important; }

div[data-testid="stStatus"] *,
div[data-testid="stStatusLabel"],
div[data-testid="stStatusLabel"] * { color: #1a1a2e !important; }

.stInfo *, .stSuccess *, .stWarning *, .stError * { color: inherit !important; }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--surface2); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 2px; }

/* ── HEADER ── */
.ladder-header {
    padding: 2.2rem 0.4rem 1.8rem;
    margin-bottom: 2rem;
    background: transparent;
    border-bottom: 1px solid var(--border);
}
.ladder-logo {
    font-family: 'EB Garamond', serif !important;
    font-size: 2.6rem; font-weight: 700;
    color: var(--ink) !important;
    margin: 0; line-height: 1; letter-spacing: -0.5px;
}
.ladder-logo span { color: var(--accent) !important; }
.ladder-logo::after {
    content: ''; display: block; width: 44px; height: 3px;
    background: var(--accent); margin-top: 12px; border-radius: 2px;
}
.ladder-sub {
    font-family: 'Source Sans 3', sans-serif !important;
    font-size: 0.86rem; color: var(--sub) !important;
    margin-top: 0.5rem; font-weight: 400; line-height: 1.55;
}
.ladder-sub strong { color: var(--accent) !important; font-weight: 700; }
.context-pill {
    display: inline-flex; align-items: center; gap: 6px;
    margin-top: 0.9rem; background: #fff5f5;
    border: 1px solid #ffa8a8; color: var(--accent) !important;
    padding: 4px 14px; border-radius: 20px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem; letter-spacing: 0.02em;
}

/* ── STEP TRAIL ── */
.step-trail {
    display: flex; align-items: center;
    margin-bottom: 2rem; background: #ffffff;
    border: 1px solid var(--border); border-radius: 12px;
    padding: 0.55rem 1.2rem;
}
.step-node {
    display: flex; align-items: center; gap: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem; color: var(--muted) !important;
    padding: 4px 10px; border-radius: 4px;
    flex: 1; justify-content: center; letter-spacing: 0.02em;
}
.step-node.active { background: #fff5f5; color: var(--accent) !important; border: 1px solid #ffa8a8; font-weight: 600; }
.step-node.done   { background: #ebfbee; color: var(--green) !important; border: 1px solid #b2f2bb; }
.step-arrow { color: var(--border2); font-size: 0.7rem; flex-shrink: 0; }

/* ── INPUTS ── */
.stTextArea > div > div > textarea {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    border-radius: 8px !important; color: #1a1a2e !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.82rem !important; line-height: 1.75 !important; box-shadow: none !important;
}
.stTextArea > div > div > textarea::placeholder { color: var(--faint) !important; }
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(201,42,42,0.1) !important;
}
.stTextInput > div > div > input {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    border-radius: 8px !important; color: #1a1a2e !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-size: 0.9rem !important; box-shadow: none !important;
}
.stTextInput > div > div > input::placeholder { color: var(--faint) !important; }
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(201,42,42,0.1) !important;
}

/* ── BUTTONS ── */
.stButton > button {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    color: #1a1a2e !important; border-radius: 8px !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 500 !important; font-size: 0.88rem !important; box-shadow: none !important;
}
.stButton > button:hover { background: var(--surface2) !important; border-color: var(--border2) !important; }
.stButton[data-testid="baseButton-primary"] > button,
.stButton > button[kind="primary"] {
    background: var(--accent) !important; border: 1px solid var(--accent) !important;
    color: #ffffff !important; font-weight: 600 !important;
}
.stButton[data-testid="baseButton-primary"] > button:hover,
.stButton > button[kind="primary"]:hover { background: #a61e1e !important; border-color: #a61e1e !important; }
.stDownloadButton > button {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    color: #1a1a2e !important; border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.74rem !important; width: 100%;
}

/* ── EXPANDER ── */
div[data-testid="stExpander"] {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    border-radius: 12px !important; margin-bottom: 1.1rem !important;
    overflow: hidden !important; box-shadow: 0 1px 2px rgba(60,40,20,0.04) !important;
}
div[data-testid="stExpander"] summary {
    background: #ffffff !important; color: #1a1a2e !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 500 !important; font-size: 0.93rem !important;
    padding: 0.9rem 1.2rem !important;
}
div[data-testid="stExpander"] summary:hover { background: var(--surface2) !important; }
div[data-testid="stExpander"] > div[role="region"] {
    background: #ffffff !important; border-top: 1px solid var(--border) !important;
    padding: 1.4rem 1.6rem 1.2rem !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important; border-bottom: 1px solid var(--border) !important;
    padding: 0 !important; gap: 0 !important; border-radius: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important; color: var(--muted) !important;
    border-radius: 0 !important; border-bottom: 2px solid transparent !important;
    margin-bottom: -2px !important; font-family: 'Source Sans 3', sans-serif !important;
    font-size: 0.87rem !important; font-weight: 400 !important; padding: 8px 18px !important;
}
.stTabs [aria-selected="true"] {
    background: transparent !important; color: var(--ink) !important;
    border-bottom: 2px solid var(--accent) !important; font-weight: 600 !important;
}
.stTabs [data-baseweb="tab-panel"] { background: transparent !important; padding: 1.2rem 0 !important; }

/* ── SELECTBOX ── */
.stSelectbox > div > div {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    color: #1a1a2e !important; border-radius: 8px !important; box-shadow: none !important;
}
.stSelectbox > div > div * { color: #1a1a2e !important; }

/* ── ALERTS ── */
.stInfo > div {
    background: #e7f5ff !important; border: 1px solid #74c0fc !important;
    border-left: 4px solid var(--accent2) !important; border-radius: 8px !important; color: #1864ab !important;
}
.stInfo > div * { color: #1864ab !important; }
.stSuccess > div {
    background: #ebfbee !important; border: 1px solid #8ce99a !important;
    border-left: 4px solid var(--green) !important; border-radius: 8px !important; color: #2b8a3e !important;
}
.stSuccess > div * { color: #2b8a3e !important; }
.stWarning > div {
    background: #fff9db !important; border: 1px solid #ffe066 !important;
    border-left: 4px solid var(--amber) !important; border-radius: 8px !important; color: #e67700 !important;
}
.stWarning > div * { color: #e67700 !important; }
.stError > div {
    background: #fff5f5 !important; border: 1px solid #ffa8a8 !important;
    border-left: 4px solid var(--accent) !important; border-radius: 8px !important; color: #c92a2a !important;
}
.stError > div * { color: #c92a2a !important; }

/* ── STATUS ── */
div[data-testid="stStatus"] {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    border-radius: 12px !important; box-shadow: none !important;
}
div[data-testid="stStatus"] * { color: #1a1a2e !important; }

/* ── PROGRESS ── */
.stProgress > div { background: var(--surface3) !important; border-radius: 4px !important; }
.stProgress > div > div > div { background: var(--accent) !important; border-radius: 4px !important; }

hr { border: none !important; border-top: 1px solid var(--rule) !important; margin: 1.5rem 0 !important; }

/* ── CUSTOM COMPONENTS ── */
.section-label {
    font-family: 'Source Sans 3', sans-serif;
    font-size: 0.7rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.12em;
    color: var(--faint) !important; margin-bottom: 6px; display: block;
}
.gene-chip {
    display: inline-block; background: #e7f0fa;
    border: none; color: #1864ab !important;
    padding: 2px 9px; border-radius: 6px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.71rem; margin: 2px;
}
.enrichment-chip {
    display: inline-block; background: #e6f4ea;
    border: none; color: #2b8a3e !important;
    padding: 3px 10px; border-radius: 6px;
    font-size: 0.72rem; margin: 2px; font-family: 'Source Sans 3', sans-serif;
}
.conf-bar-wrap { margin: 5px 0 10px; }
.conf-label {
    font-family: 'JetBrains Mono', monospace; font-size: 0.68rem;
    color: var(--sub) !important;
    margin-bottom: 5px;
    display: flex; justify-content: space-between;
}
.conf-bar { height: 6px; background: var(--surface3); border-radius: 4px; overflow: hidden; }
.conf-bar-fill { height: 100%; transition: width 0.3s ease; border-radius: 3px; }
.process-heading {
    font-family: 'EB Garamond', serif; font-size: 1.05rem;
    font-weight: 500; color: var(--ink) !important;
    margin: 4px 0 10px; line-height: 1.45;
}
.final-process {
    font-family: 'EB Garamond', serif; font-size: 1.2rem;
    font-weight: 600; margin: 4px 0 10px; line-height: 1.3; color: var(--ink) !important;
}
.badge {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 11px; border-radius: 999px;
    font-size: 0.76rem; font-weight: 500; font-family: 'Source Sans 3', sans-serif;
}
.badge-conflict { background: #fff4e0; color: #b35c00 !important; }
.badge-ok       { background: #e6f4ea; color: #2b8a3e !important; }
.badge-paper    { background: #e7f0fa; color: #1864ab !important; }
.badge-star     { background: #fdecec; color: #c92a2a !important; }
.result-head {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 16px; margin-bottom: 10px;
}
.result-kicker {
    font-family: 'Source Sans 3', sans-serif; font-size: 0.78rem;
    color: var(--faint) !important; margin-bottom: 2px;
}
.result-title {
    font-family: 'EB Garamond', serif; font-size: 1.55rem; font-weight: 500;
    color: var(--ink) !important; line-height: 1.25; margin: 0;
}
.result-score {
    font-family: 'EB Garamond', serif; font-size: 2.1rem; font-weight: 500;
    line-height: 1; text-align: right; white-space: nowrap;
}
.result-score small {
    display: block; font-family: 'Source Sans 3', sans-serif;
    font-size: 0.72rem; color: var(--faint) !important; margin-top: 4px;
}
.stMarkdown .conf-high, [data-testid="stMarkdownContainer"] .conf-high { color: #2b8a3e !important; }
.stMarkdown .conf-mid,  [data-testid="stMarkdownContainer"] .conf-mid  { color: #d9480f !important; }
.stMarkdown .conf-low,  [data-testid="stMarkdownContainer"] .conf-low  { color: #c92a2a !important; }
[data-testid="stMarkdownContainer"] .gene-chip { color: #1864ab !important; }
[data-testid="stMarkdownContainer"] .enrichment-chip { color: #2b8a3e !important; }
[data-testid="stMarkdownContainer"] .paper-meta a { color: #1864ab !important; font-weight: 500; }
.col-card {
    background: var(--surface2); border-radius: 10px; padding: 0.8rem 0.95rem 0.3rem;
    height: 100%;
}
.col-label {
    font-family: 'Source Sans 3', sans-serif; font-size: 0.78rem;
    color: var(--faint) !important; margin-bottom: 4px;
}
.paper-card {
    background: transparent; border: none;
    border-left: 3px solid var(--accent); border-radius: 0;
    padding: 0.35rem 0 0.35rem 1rem; margin-bottom: 1rem;
}
.paper-card.top-journal { border-left-color: var(--accent); }
.paper-title {
    font-family: 'EB Garamond', serif; font-weight: 500;
    font-size: 0.97rem; color: var(--ink) !important;
    margin-bottom: 4px; line-height: 1.5;
}
.paper-meta {
    font-family: 'Source Sans 3', sans-serif; font-size: 0.8rem;
    color: var(--faint) !important; margin-bottom: 6px;
}
.paper-meta a { color: var(--accent2) !important; }
.paper-abstract {
    font-size: 0.83rem; color: var(--sub) !important;
    line-height: 1.7; font-family: 'Source Sans 3', sans-serif;
}
.paper-scroll { max-height: 540px; overflow-y: auto; padding-right: 6px; }
.metrics-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }
.metric-box {
    background: #ffffff; border: 1px solid var(--border);
    border-radius: 10px; padding: 0.85rem 0.9rem; text-align: center;
}
.metric-num {
    font-family: 'EB Garamond', serif; font-size: 1.75rem;
    font-weight: 600; color: var(--ink) !important; line-height: 1;
}
.metric-lbl {
    font-family: 'Source Sans 3', sans-serif; font-size: 0.64rem;
    font-weight: 700; color: var(--faint) !important;
    text-transform: uppercase; letter-spacing: 0.1em; margin-top: 3px;
}

/* ── RAW OUTPUT ── */
.raw-output-block {
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 10px; padding: 1rem 1.2rem;
    overflow-x: auto; overflow-y: auto; max-height: 600px; margin-bottom: 1rem;
}
.raw-output-block pre {
    margin: 0; white-space: pre-wrap; word-break: break-word;
    font-family: 'JetBrains Mono', monospace; font-size: 0.75rem;
    line-height: 1.75; color: var(--sub) !important;
    background: transparent; border: none !important;
}
.raw-output-label {
    font-family: 'JetBrains Mono', monospace; font-size: 0.66rem; font-weight: 600;
    color: var(--faint) !important; text-transform: uppercase; letter-spacing: 0.12em;
    margin: 0 0 6px; display: flex; align-items: center; gap: 8px;
}
.raw-output-label::after { content: ''; flex: 1; height: 1px; background: var(--border); }

/* ── NCBI key input hint ── */
.key-hint {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; color: var(--faint) !important;
    margin-top: 3px; line-height: 1.5;
}

/* ── PROGRESS PANEL ── */
.progress-step {
    font-family: 'JetBrains Mono', monospace; font-size: 0.75rem;
    color: var(--muted) !important; padding: 3px 0;
    display: flex; align-items: center; gap: 8px;
}
.progress-step.active { color: var(--accent) !important; font-weight: 600; }
.progress-step.done   { color: var(--green) !important; }
</style>
""", unsafe_allow_html=True)

# ─── Constants ────────────────────────────────────────────────────────────────
DEEPSEEK_URL   = "https://api.deepseek.com/v1/chat/completions"
OPENAI_URL     = "https://api.openai.com/v1/chat/completions"
CLAUDE_URL     = "https://api.anthropic.com/v1/messages"
NCBI_BASE      = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
JOURNAL_LIST_FILE = "LADDER_journal_list.csv"
UNKNOWN_PROCESS_LABEL = "unknown process"

PROVIDER_LABELS = {
    "deepseek": "DeepSeek",
    "openai":   "GPT (OpenAI)",
    "claude":   "Claude (Anthropic)",
}
PROVIDER_MODELS = {
    "deepseek": "deepseek-chat",
    "openai":   "gpt-4o",
    "claude":   "claude-sonnet-4-6",
}
PROVIDER_KEY_PLACEHOLDER = {
    "deepseek": "sk-…",
    "openai":   "sk-…",
    "claude":   "sk-ant-…",
}

# ─── Session State ────────────────────────────────────────────────────────────
_DEFAULTS = {
    "llm_provider":     "deepseek",
    "api_key_deepseek": "",
    "api_key_openai":   "",
    "api_key_claude":   "",
    "ncbi_email":    "",
    "ncbi_key":      "",
    # context removed — system_prompt carries disease focus
    "pubmed_terms":  "Acute Myeloid Leukemia, AML, leukemia",
    "system_prompt": (
        "You are a bioinformatics expert. Focus on Acute Myeloid Leukemia (AML). "
        "Provide detailed pathway analysis with scientific literature support. "
        "Always cite specific papers when discussing pathway relationships."
    ),
    "results":       [],
    "step":          0,
    "running":       False,
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ─── Journal Loading — LADDER journal list ───────────────────────────────────
@st.cache_resource
def load_ladder_journals():
    try:
        journal_df = pd.read_csv(JOURNAL_LIST_FILE, sep=",")
        journal_df.columns = [c.strip() for c in journal_df.columns]

        hq_issn_set   = set()
        hq_eissn_set  = set()
        journal_names = []

        for _, jr in journal_df.iterrows():
            issn  = str(jr.get("issn_print",  "")).strip().replace("-", "").upper()
            eissn = str(jr.get("issn_online", "")).strip().replace("-", "").upper()
            name  = str(jr.get("journal", "")).strip()

            if issn  and issn  != "NAN": hq_issn_set.add(issn)
            if eissn and eissn != "NAN": hq_eissn_set.add(eissn)
            if name and name.upper() != "NAN": journal_names.append(name)

        normalized_set = {_normalize_journal(j) for j in journal_names}
        return hq_issn_set, hq_eissn_set, normalized_set, journal_names

    except FileNotFoundError:
        st.warning(f"⚠️ {JOURNAL_LIST_FILE} not found — no papers will match the journal list.")
        return set(), set(), set(), []


def _normalize_journal(name: str) -> str:
    if not name:
        return ""
    name = str(name).lower()
    name = name.split(" : ")[0].split(" - ")[0]  # strip subtitles
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def _normalize_issn(val) -> str:
    if not val or (isinstance(val, float) and pd.isna(val)):
        return ""
    return str(val).strip().replace("-", "").upper()


def _is_unknown(process_name: str) -> bool:
    """True for 'unknown process' and the annotation prompt's 'Unknown Pathway'
    (also the parser fallback 'Unknown Process WITH/WITHOUT Enrichment')."""
    n = str(process_name or "").strip().lower()
    return n == UNKNOWN_PROCESS_LABEL or n.startswith("unknown pathway") or n.startswith("unknown process")


def _is_high_quality_paper(paper: Dict, hq_issn_set: set, hq_eissn_set: set,
                            top_journals_normalized: set) -> bool:
    if _normalize_issn(paper.get("issn")) in hq_issn_set - {""}:
        return True
    if _normalize_issn(paper.get("eissn")) in hq_eissn_set - {""}:
        return True
    norm = _normalize_journal(paper.get("journal", ""))
    if norm and norm in top_journals_normalized:  # exact match only
        return True
    return False


HQ_ISSN_SET, HQ_EISSN_SET, TOP_JOURNALS_NORMALIZED, _TOP_JOURNALS_LIST = load_ladder_journals()


# ─── Helpers ──────────────────────────────────────────────────────────────────
def conf_bar_html(score: float, label: str, delta_icon: str = "") -> str:
    pct   = max(0, min(100, int(score * 100)))
    color = "#2b8a3e" if score >= 0.7 else ("#e67700" if score >= 0.4 else "#c92a2a")
    return f"""
    <div class="conf-bar-wrap">
        <div class="conf-label">
            <span>{label}</span>
            <span class="{conf_class(score)}" style="font-weight:500">{delta_icon}</span>
        </div>
        <div class="conf-bar">
            <div class="conf-bar-fill" style="width:{pct}%; background:{color}"></div>
        </div>
    </div>"""


def conf_class(score: float) -> str:
    return "conf-high" if score >= 0.7 else ("conf-mid" if score >= 0.4 else "conf-low")


def delta_icon(before: float, after: float) -> str:
    d = after - before
    if d > 0.05:  return "↑"
    if d < -0.05: return "↓"
    return "→"


def gene_chips(genes: List[str]) -> str:
    return " ".join(f'<span class="gene-chip">{g}</span>' for g in genes)


def enrich_chips(pathways: List[str]) -> str:
    return " ".join(
        f'<span class="enrichment-chip">{p[:60]}{"…" if len(p) > 60 else ""}</span>'
        for p in pathways[:12]
    )


# ─── Community Parser ─────────────────────────────────────────────────────────
def parse_communities(text: str) -> Dict[str, List[str]]:
    joined_lines: List[str] = []
    buffer = ""
    for raw_line in text.split("\n"):
        stripped = raw_line.strip()
        if re.match(
            r"(?:Refined\s+)?(?:Community|Gene\s*Set|Set)\s*\d+\s*:|^\d+\s*:",
            stripped, re.IGNORECASE
        ):
            if buffer:
                joined_lines.append(buffer)
            buffer = stripped
        elif buffer:
            buffer += " " + stripped
        else:
            joined_lines.append(stripped)
        if buffer and ("[" not in buffer or "]" in buffer):
            joined_lines.append(buffer)
            buffer = ""
    if buffer:
        joined_lines.append(buffer)

    PATTERN = re.compile(
        r"(?:(?:Refined\s+)?(?:Community|Gene\s*Set|Set)\s*)?(\d+)\s*:\s*\[?(.+?)\]?$",
        re.IGNORECASE,
    )
    communities: Dict[str, List[str]] = {}
    auto_idx = 1
    for line in joined_lines:
        if not line:
            continue
        m = PATTERN.match(line)
        if m:
            comm_id = m.group(1)
            raw     = m.group(2)
        else:
            if "," in line and re.search(r"\b[A-Z][A-Z0-9]{1,}", line):
                comm_id = str(auto_idx)
                raw     = line
                auto_idx += 1
            else:
                continue
        genes = [
            g.strip().strip("'\"\'").strip()
            for g in raw.split(",")
            if g.strip().strip("'\"\'").strip()
        ]
        if genes:
            communities[comm_id] = genes
    return communities


# ─── Enrichment ───────────────────────────────────────────────────────────────
def perform_enrichment(genes: List[str]) -> List[str]:
    try:
        dbs = ["GO_Biological_Process_2021", "Reactome_2022", "KEGG_2021_Human"]
        out = []
        time.sleep(1.2)
        for db in dbs:
            enr = gp.enrichr(gene_list=genes, gene_sets=[db], organism="human",
                             outdir=None, no_plot=True, cutoff=0.01)
            df = enr.results
            if not df.empty:
                df = df.sort_values("Adjusted P-value")
                out += list(df.head(5)["Term"])
        return list(set(out))
    except Exception as e:
        st.error(f"Enrichment error: {type(e).__name__}: {e}")
        return []


# ─── LLM call (provider-agnostic) ────────────────────────────────────────────
def _llm_call(provider: str, api_key: str, system: str, prompt: str,
              max_tokens: int = 4000) -> str:
    """Dispatch a chat completion to DeepSeek, OpenAI, or Claude,
    always returning plain text content."""

    if provider in ("deepseek", "openai"):
        url   = DEEPSEEK_URL if provider == "deepseek" else OPENAI_URL
        model = PROVIDER_MODELS[provider]
        hdrs  = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        body  = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": prompt},
            ],
            "temperature": 0,
            "max_tokens":  max_tokens,
        }
        r = requests.post(url, headers=hdrs, json=body, timeout=180)
        if r.status_code == 200:
            return r.json()["choices"][0]["message"]["content"]
        raise Exception(f"{provider} {r.status_code}: {r.text[:300]}")

    elif provider == "claude":
        hdrs = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        body = {
            "model": PROVIDER_MODELS["claude"],
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": prompt}],
        }
        r = requests.post(CLAUDE_URL, headers=hdrs, json=body, timeout=180)
        if r.status_code == 200:
            content = r.json().get("content", [])
            return "".join(b.get("text", "") for b in content if b.get("type") == "text")
        raise Exception(f"claude {r.status_code}: {r.text[:300]}")

    raise ValueError(f"Unknown provider: {provider}")


# ─── Annotation Prompt ────────────────────────────────────────────────────────
# context parameter removed — system prompt already carries disease focus
def create_all_in_one_prompt(
    genes: List[str],
    enrichment_pathways: List[str],
) -> str:
    enrichment_section = ""
    if enrichment_pathways:
        enrichment_section = "\nEnrichment Analysis Results:\n" + "\n".join(f"- {p}" for p in enrichment_pathways)
    genes_str = ", ".join(genes)
    enrichment_instruction = "Using the enrichment pathways above (if any), provide an analysis of the gene set"

    return f"""You are a bioinformatics expert conducting pathway analysis of gene sets. For the gene set: [{genes_str}]{enrichment_section}

Please perform analysis in clearly labeled sections:

===== SECTION 1: ANALYSIS WITH ENRICHMENT =====
{enrichment_instruction}:
1. Propose a concise, descriptive name for the biological process
2. Assign a confidence score (0.00-1.00) for this process
3. Provide explicit reasoning for choosing this pathway/process
4. List the specific genes from the gene set that contribute to the process
5. IMPORTANT: A minimum of TWO genes from the gene set MUST be associated with a common biological process to annotate it as a valid pathway
6. If there isn't sufficient evidence or fewer than two genes are associated with a common pathway, label as "Unknown Pathway" with a low confidence score

Output format for this section:
PROCESS WITH ENRICHMENT: [Process Name] ([Confidence Score])

PATHWAY REASONING WITH ENRICHMENT:
[Your explicit reasoning for choosing this pathway/process]

CONTRIBUTING GENES WITH ENRICHMENT:
[Comma-separated list of contributing genes]

ANALYSIS TEXT WITH ENRICHMENT:
[Detailed analysis text explaining the biological significance and mechanisms of this process, without citations]

===== SECTION 2: ANALYSIS WITHOUT ENRICHMENT =====
Based SOLELY on your knowledge of these genes, without considering the enrichment results:
1. Propose a concise, descriptive name for the biological process
2. Assign a confidence score (0.00-1.00) for this process
3. List the specific genes from the gene set that are involved in the process
4. IMPORTANT: A minimum of TWO genes from the gene set MUST be associated with a common biological process to annotate it as a valid pathway
5. IMPORTANT: If there isn't sufficient evidence or fewer than two genes share a common biological function, label as "Unknown Pathway" with a low confidence score

Output format for this section:
PROCESS WITHOUT ENRICHMENT: [Process Name] ([Confidence Score])

CONTRIBUTING GENES WITHOUT ENRICHMENT:
[Comma-separated list of contributing genes]

PATHWAY REASONING WITHOUT ENRICHMENT:
[Your explicit reasoning for choosing this pathway/process]

ANALYSIS TEXT WITHOUT ENRICHMENT:
[Detailed analysis text explaining the biological significance and mechanisms of this process, without citations]

===== SECTION 3: FINAL PROCESS SELECTION =====
Compare both analyses and provide:
1. Which process (with or without enrichment) has higher confidence and why
2. Final reasoning for the chosen process

Output format for this section:
FINAL PROCESS REASONING:
[Detailed explanation of why you chose the final process, comparing both analyses and explaining which one provides stronger evidence]

Analytical Guidelines:
- Be concise and avoid unnecessary words
- Be factual without editorializing
- Be specific, avoiding overly general statements
- Avoid listing individual protein facts
- Group proteins by similar functions
- Discuss their interplay, synergistic or antagonistic effects
- Focus on functional integration within the system
- Include at least 2-3 specific paper citations when discussing established pathway relationships

Confidence Score Instructions:
- Assign a score from 0.00 to 1.00
- 0.00 indicates lowest confidence
- 1.00 reflects highest confidence
- Base the score on the proportion of genes participating in the identified process"""


# ─── Validation Prompt ────────────────────────────────────────────────────────
def create_validation_prompt(
        gene_set_id: str, genes: List[str],
        proc_with: str, conf_with: float,
        proc_without: str, conf_without: float,
        analysis_with: str, analysis_without: str,
        papers: List[Dict]) -> str:

    genes_str = ", ".join(genes)
    papers_section = ""
    for i, p in enumerate(papers, 1):
        papers_section += (f"PAPER {i} ({p['first_author']} et al.):\n"
                           f"Title: {p['title']}\n"
                           f"Authors: {p['authors']}\n"
                           f"Journal: {p['journal']} ({p['year']})\n"
                           f"Genes Mentioned: {', '.join(p['genes_mentioned'])}\n"
                           f"Abstract: {p['abstract']}\n\n")

    return f"""You are a scientific expert in genomics and bioinformatics tasked with validating gene set analysis results using ONLY the provided literature.

GENE SET ID: {gene_set_id}
GENES: {genes_str}

ORIGINAL ANALYSIS WITH ENRICHMENT:
Process Name: {proc_with}
Original Confidence Score: {conf_with}
Analysis: {analysis_with[:1000]}...

ORIGINAL ANALYSIS WITHOUT ENRICHMENT:
Process Name: {proc_without}
Original Confidence Score: {conf_without}
Analysis: {analysis_without[:1000]}...

PROVIDED LITERATURE (USE ONLY THESE STUDIES):
{papers_section}

VALIDATION TASK:
Based STRICTLY on the provided literature above, evaluate both analyses and provide updated confidence scores.

**ABSOLUTE REQUIREMENT FOR PAPER CITATIONS:**
Whenever you reference a paper anywhere in your response, always use the exact label given in that paper's PAPER header:
"Paper X (FirstAuthorLastName et al.)"
For example: "Paper 3 (Nakamura et al.) shows..." or "supported by Paper 1 (Chen et al.) and Paper 4 (Okafor et al.)"
Copy the surname EXACTLY as it appears in the PAPER header - do NOT re-derive it from the Authors line.
Do NOT use bare numbers like "Paper 3" alone, and do NOT spell out full titles or complete author lists in-line - the first-author-et-al form is sufficient everywhere in the response.

CRITICAL REQUIREMENTS:
1. Use ONLY the provided papers - do not add external knowledge
2. For each process, check if the genes are supported by the literature
3. Provide updated confidence scores based on evidence strength
4. Select the better-supported process as the final choice
5. **MANDATORY: When referencing papers by number anywhere in your analysis text, always use the "Paper X (FirstAuthor et al.)" label from the PAPER header - never bare numbers, never full citations.**
6. The final selected process MUST be either:
   (a) exactly one of the two original process names, OR
   (b) "Neither process" ONLY if both updated confidence scores (Updated Confidence With Enrichment, Updated Confidence Without Enrichment) are <= 0.05.

7. The final confidence MUST follow:
   - If a process is selected: Final Confidence = the updated confidence of that selected process.
   - If "Neither process" is selected: Final Confidence = max(Updated Confidence With Enrichment, Updated Confidence Without Enrichment).

FORMAT YOUR RESPONSE EXACTLY AS FOLLOWS (plain text, no markdown bold):

VALIDATION OF ENRICHMENT ANALYSIS:
Evidence Assessment: [Detailed assessment based strictly on provided papers]
Original Confidence: {conf_with}
Updated Confidence: [Your revised score 0.00-1.00 based on literature evidence]
Supporting Papers: [List paper numbers that support this process]

VALIDATION OF DIRECT ANALYSIS:
Evidence Assessment: [Detailed assessment based strictly on provided papers]
Original Confidence: {conf_without}
Updated Confidence: [Your revised score 0.00-1.00 based on literature evidence]
Supporting Papers: [List paper numbers that support this process]

FINAL PROCESS SELECTION:
Selected Process: [Choose the better-supported process name]
Final Confidence: [The updated confidence score for your selected process]
Selection Reasoning: [Explain why this process has stronger literature support]

CONFLICT ANALYSIS:
Review all papers for contradictory evidence about gene functions, pathway assignments, or experimental results.
CONFLICTING_EVIDENCE_FOUND: [TRUE/FALSE]
CONFLICT_DESCRIPTION: [Brief description of any conflicts found, or "No conflicts detected"]

VALIDATION ANALYSIS TEXT:
[Comprehensive summary of all changes made, reasoning for confidence adjustments, and evidence from the provided studies that led to the final process selection.
Use "Paper X (FirstAuthor et al.)" format for any paper references.]"""


# ─── Response Parsers ─────────────────────────────────────────────────────────
def _clean(text: str) -> str:
    if not text or not isinstance(text, str):
        return text or ""
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*",     r"\1", text)
    text = re.sub(r"(?<!\w)\*(?!\w)", "",    text)
    return text.strip()


def _extract_section(text: str, section_name: str) -> str:
    patterns = [
        rf"{re.escape(section_name)}:\s*(.*?)(?=\n\n[\w\s]+:|===|$)",
        rf"{re.escape(section_name)}:\s*(.*?)(?=\n[A-Z][A-Z\s]+:|$)",
        rf"{re.escape(section_name)}:\s*(.*?)(?=\n\*\*|$)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.DOTALL | re.IGNORECASE)
        if m:
            result = m.group(1).strip()
            if result:
                return _clean(result)
    return f"{section_name} not found"


def _extract_process_info(text: str, prefix: str) -> Tuple[str, float]:
    patterns = [
        rf"PROCESS {prefix} ENRICHMENT:\s*([^(]+?)\s*\(([0-9.]+)\)",
        rf"PROCESS {prefix} ENRICHMENT:\s*([^(]*?)\s*\(\s*([0-9.]+)\s*\)",
        rf"PROCESS {prefix} ENRICHMENT:\s*(.*?)\s*\(\s*Confidence Score:\s*([0-9.]+)\s*\)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE | re.DOTALL)
        if m:
            name = _clean(m.group(1).strip())
            try:
                conf = float(m.group(2))
                if name and conf >= 0:
                    return name, conf
            except ValueError:
                continue
    simple = rf"PROCESS {prefix} ENRICHMENT:\s*(.*?)(?=\n|$)"
    m = re.search(simple, text, re.IGNORECASE)
    if m:
        name = _clean(re.sub(r"\s*\([^)]*$", "", m.group(1)).strip())
        return name, 0.0
    return f"Unknown Process {prefix} Enrichment", 0.0


def _parse_validation(response: str) -> Dict[str, Any]:
    res: Dict[str, Any] = {}
    m = re.search(r"VALIDATION OF ENRICHMENT ANALYSIS:.*?Updated Confidence:[\s*]*([\d.]+)", response, re.DOTALL)
    if m: res["conf_with_after"]    = float(m.group(1))
    m = re.search(r"VALIDATION OF DIRECT ANALYSIS:.*?Updated Confidence:[\s*]*([\d.]+)",    response, re.DOTALL)
    if m: res["conf_without_after"] = float(m.group(1))
    m = re.search(r"Selected Process:[\s*]*(.+?)(?=\n|$)", response)
    if m: res["final_process"]  = m.group(1).strip().strip("*").strip()
    m = re.search(r"Final Confidence:[\s*]*([\d.]+)", response)
    if m: res["final_conf"]     = float(m.group(1))
    m = re.search(r"CONFLICTING_EVIDENCE_FOUND:[\s*]*(TRUE|FALSE)", response, re.IGNORECASE)
    res["conflict"] = (m.group(1).upper() == "TRUE") if m else False
    m = re.search(r"CONFLICT_DESCRIPTION:[\s*]*(.+?)(?=\n\s*\n|VALIDATION ANALYSIS TEXT:|\Z)", response, re.DOTALL)
    res["conflict_desc"] = m.group(1).strip() if m else "No conflicts detected"
    m = re.search(r"VALIDATION ANALYSIS TEXT:[\s*]*(.+?)\Z", response, re.DOTALL)
    res["validation_text"] = m.group(1).strip() if m else "No analysis provided"
    return res


def _papers_used(papers: List[Dict]) -> List[str]:
    """Code-built list of the papers sent to the LLM (same numbering as the prompt)."""
    return [
        "Paper {n} ({fa} et al.) | {title} | {journal} ({year}) | PMID: {pmid}".format(
            n=i, fa=p["first_author"], title=str(p["title"]).replace("|", "/"),
            journal=p["journal"], year=p["year"], pmid=p.get("pmid") or "N/A",
        )
        for i, p in enumerate(papers, 1)
    ]


# ─── PubMed Fetching ──────────────────────────────────────────────────────────
def build_pubmed_query(genes: List[str], pubmed_terms: str) -> str:
    gene_terms = " OR ".join(f'"{g}"[Title/Abstract]' for g in genes)
    ctx_parts = [
        re.sub(r"[()]+", "", c).strip()
        for c in pubmed_terms.split(",")
        if re.sub(r"[()]+", "", c).strip()
    ]
    ctx_terms = " OR ".join(f'"{c}"[Title/Abstract]' for c in ctx_parts)
    today = date.today().strftime("%Y/%m/%d")
    return (
        f'({gene_terms}) AND ({ctx_terms})'
        f' AND ("2015/01/01"[PDAT] : "{today}"[PDAT])'
    )


def fetch_pubmed_papers(
    genes: List[str],
    pubmed_terms: str,
    ncbi_email: str,
    ncbi_key: str,
    max_papers: int = 50,
) -> List[Dict]:

    query = build_pubmed_query(genes, pubmed_terms)

    def _params(extra: dict) -> dict:
        p = {**extra}
        if ncbi_email:
            p["email"] = ncbi_email
            p["tool"]  = "LADDER_GeneSetAnnotator"
        if ncbi_key:
            p["api_key"] = ncbi_key
        return p

    try:
        time.sleep(0.34)
        r = requests.post(
            f"{NCBI_BASE}/esearch.fcgi",
            data=_params({
                "db": "pubmed", "term": query,
                "retmax": 300, "retmode": "json", "sort": "relevance",
            }),
            timeout=30,
        )
        pmids = r.json().get("esearchresult", {}).get("idlist", [])
    except Exception:
        return []

    if not pmids:
        return []

    try:
        time.sleep(0.34)
        r2 = requests.get(
            f"{NCBI_BASE}/efetch.fcgi",
            params=_params({
                "db": "pubmed", "id": ",".join(pmids[:300]),
                "rettype": "abstract", "retmode": "xml",
            }),
            timeout=60,
        )
        root = ET.fromstring(r2.content)
    except Exception:
        return []

    seen_pmids: set    = set()
    papers: List[Dict] = []

    for art in root.findall(".//PubmedArticle"):
        try:
            pm   = art.find(".//PMID")
            pmid = pm.text.strip() if pm is not None and pm.text else ""
            if pmid in seen_pmids:
                continue
            seen_pmids.add(pmid)

            abs_parts = art.findall(".//AbstractText")
            abstract  = " ".join("".join(p.itertext()) for p in abs_parts).strip()
            if not abstract:
                continue

            te    = art.find(".//ArticleTitle")
            title = "".join(te.itertext()).strip() if te is not None else "No title"

            je      = art.find(".//Journal/Title")
            journal = je.text.strip() if je is not None and je.text else "Unknown"

            ye   = art.find(".//PubDate/Year")
            year = ye.text if ye is not None else "Unknown"

            auth_els = art.findall(".//Author")
            first_author = "Unknown"
            for a in auth_els:
                ln = a.findtext("LastName", "") or a.findtext("CollectiveName", "")
                if ln:
                    first_author = ln.strip()
                    break
            names    = []
            for a in auth_els[:6]:
                ln = a.findtext("LastName", "")
                fn = a.findtext("ForeName", "")
                if ln:
                    names.append(f"{ln} {fn}".strip())
            authors = ", ".join(names) + (" et al." if len(auth_els) > 6 else "")

            issn, eissn = "", ""
            for issn_elem in art.findall(".//Journal/ISSN"):
                issn_type = issn_elem.get("IssnType", "")
                if issn_type == "Print":
                    issn  = issn_elem.text or ""
                elif issn_type == "Electronic":
                    eissn = issn_elem.text or ""

            mentioned = [
                g for g in genes
                if re.search(rf"\b{re.escape(g)}\b", abstract, re.IGNORECASE)
            ]
            if not mentioned:
                continue

            paper = {
                "title":           title,
                "authors":         authors,
                "first_author":    first_author,
                "journal":         journal,
                "issn":            issn,
                "eissn":           eissn,
                "year":            year,
                "pmid":            pmid,
                "abstract":        abstract[:500] + ("..." if len(abstract) > 500 else ""),
                "genes_mentioned": mentioned,
                "gene_count":      len(mentioned),
            }
            paper["is_top_journal"] = _is_high_quality_paper(
                paper, HQ_ISSN_SET, HQ_EISSN_SET, TOP_JOURNALS_NORMALIZED
            )
            # Only papers from journals on the LADDER journal list are kept
            if paper["is_top_journal"]:
                papers.append(paper)

        except Exception:
            continue

    papers.sort(key=lambda x: x["gene_count"], reverse=True)
    return papers[:max_papers]


# ─── Main Pipeline ────────────────────────────────────────────────────────────
def run_pipeline(
    communities: Dict[str, List[str]],
    provider: str,
    api_key: str,
    pubmed_terms: str,
    ncbi_email: str,
    ncbi_key: str,
    system_prompt: str,
) -> List[Dict]:
    results = []
    total   = len(communities)

    st.markdown("#### ⚙️ Pipeline Progress")
    progress_bar   = st.progress(0, text="Starting…")
    progress_label = st.empty()

    for idx, (comm_id, genes) in enumerate(communities.items(), 1):

        pct = int((idx - 1) / total * 100)
        progress_bar.progress(pct, text=f"Community {comm_id}  ({idx}/{total})")
        progress_label.markdown(
            f'<div class="progress-step active">▶ Processing Gene Set {comm_id} '
            f'— {len(genes)} genes</div>',
            unsafe_allow_html=True,
        )

        with st.status(
            f"Gene Set {comm_id}  ·  {len(genes)} genes  ({idx}/{total})",
            expanded=True,
        ) as status:
            r: Dict[str, Any] = {"community_id": comm_id, "genes": genes}

            # 1 — Enrichment
            status.update(label=f"Gene Set {comm_id} · 🔬 Step 1/4 — Enrichment analysis…")
            r["enrichment"] = perform_enrichment(genes)

            # 2 — Annotation
            status.update(label=f"Gene Set {comm_id} · 🤖 Step 2/4 — LLM annotation…")
            prompt    = create_all_in_one_prompt(genes, r["enrichment"])
            full_text = _llm_call(provider, api_key, system_prompt, prompt, max_tokens=4000)
            r["full_text"] = full_text

            proc_with,    conf_with    = _extract_process_info(full_text, "WITH")
            proc_without, conf_without = _extract_process_info(full_text, "WITHOUT")
            r.update({
                "proc_with":        proc_with,
                "conf_with":        conf_with,
                "proc_without":     proc_without,
                "conf_without":     conf_without,
                "analysis_with":    _extract_section(full_text, "ANALYSIS TEXT WITH ENRICHMENT"),
                "analysis_without": _extract_section(full_text, "ANALYSIS TEXT WITHOUT ENRICHMENT"),
                "genes_with":       _extract_section(full_text, "CONTRIBUTING GENES WITH ENRICHMENT"),
                "genes_without":    _extract_section(full_text, "CONTRIBUTING GENES WITHOUT ENRICHMENT"),
                "reason_with":      _extract_section(full_text, "PATHWAY REASONING WITH ENRICHMENT"),
                "reason_without":   _extract_section(full_text, "PATHWAY REASONING WITHOUT ENRICHMENT"),
            })

            # ── Unknown process guard ─────────────────────────────────────────
            with_is_unknown    = _is_unknown(proc_with)
            without_is_unknown = _is_unknown(proc_without)
            if with_is_unknown:
                proc_with, conf_with = UNKNOWN_PROCESS_LABEL, 0.0
                r["analysis_with"]   = "Unknown process - not validated."
            if without_is_unknown:
                proc_without, conf_without = UNKNOWN_PROCESS_LABEL, 0.0
                r["analysis_without"]      = "Unknown process - not validated."
            r.update({"proc_with": proc_with, "conf_with": conf_with,
                      "proc_without": proc_without, "conf_without": conf_without})

            if with_is_unknown and without_is_unknown:
                r.update({
                    "papers":             [],
                    "papers_used":        [],
                    "val_raw":            "",
                    "conf_with_after":    0.0,
                    "conf_without_after": 0.0,
                    "final_process":      UNKNOWN_PROCESS_LABEL,
                    "final_conf":         0.0,
                    "validation_text":    "Both processes are unknown - validation skipped.",
                    "conflict":           False,
                    "conflict_desc":      "Both processes unknown - no validation performed",
                })
                status.update(
                    label=f"Gene Set {comm_id} · ✔ Done — both processes unknown, validation skipped",
                    state="complete",
                )
                results.append(r)
                continue

            # 3 — PubMed (only papers from the LADDER journal list, max 50, most genes first)
            status.update(label=f"Gene Set {comm_id} · 📚 Step 3/4 — Fetching PubMed papers…")
            papers           = fetch_pubmed_papers(genes, pubmed_terms, ncbi_email, ncbi_key, max_papers=50)
            r["papers"]      = papers
            r["papers_used"] = _papers_used(papers)

            # 4 — Validation
            status.update(label=f"Gene Set {comm_id} · ✅ Step 4/4 — Validating against {len(papers)} papers…")
            if papers:
                val_prompt = create_validation_prompt(
                    comm_id, genes,
                    proc_with,    conf_with,
                    proc_without, conf_without,
                    r["analysis_with"], r["analysis_without"],
                    papers,
                )
                val_raw = _llm_call(provider, api_key, system_prompt, val_prompt, max_tokens=8000)
                parsed  = _parse_validation(val_raw)
                conf_with_after    = 0.0 if with_is_unknown    else parsed.get("conf_with_after",    conf_with)
                conf_without_after = 0.0 if without_is_unknown else parsed.get("conf_without_after", conf_without)
                r.update({
                    "val_raw":            val_raw,
                    "conf_with_after":    conf_with_after,
                    "conf_without_after": conf_without_after,
                    "final_process":      parsed.get("final_process",      proc_with),
                    "final_conf":         parsed.get("final_conf",         conf_with),
                    "validation_text":    parsed.get("validation_text",    "No analysis provided"),
                    "conflict":           parsed.get("conflict",           False),
                    "conflict_desc":      parsed.get("conflict_desc",      "No conflicts detected"),
                })
            else:
                final = proc_with if conf_with >= conf_without else proc_without
                r.update({
                    "val_raw":            "",
                    "conf_with_after":    conf_with,
                    "conf_without_after": conf_without,
                    "final_process":      final,
                    "final_conf":         max(conf_with, conf_without),
                    "validation_text":    "No PubMed papers from the LADDER journal list found for these genes.",
                    "conflict":           False,
                    "conflict_desc":      "No papers available.",
                })

            status.update(
                label=f"Gene Set {comm_id} · ✔ Done — {len(papers)} papers",
                state="complete",
            )

        results.append(r)

    progress_bar.progress(100, text=f"✅ All {total} gene sets processed")
    progress_label.markdown(
        f'<div class="progress-step done">✔ Pipeline complete — {total} gene sets annotated & validated</div>',
        unsafe_allow_html=True,
    )

    return results


# ════════════════════════════════════════════════════════════════════════════════
#   UI
# ════════════════════════════════════════════════════════════════════════════════

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:

    # ── LLM Provider + API key ────────────────────────────────────────────────
    st.markdown('<span class="section-label">LLM Provider</span>', unsafe_allow_html=True)
    _provider_options = ["deepseek", "openai", "claude"]
    selected_provider = st.selectbox(
        "LLM Provider",
        options=_provider_options,
        format_func=lambda p: PROVIDER_LABELS[p],
        index=_provider_options.index(st.session_state.llm_provider),
        label_visibility="collapsed",
    )
    st.session_state.llm_provider = selected_provider

    st.markdown('<span class="section-label">' + PROVIDER_LABELS[selected_provider] + ' API Key</span>', unsafe_allow_html=True)
    _key_field = f"api_key_{selected_provider}"
    ak = st.text_input(
        f"{PROVIDER_LABELS[selected_provider]} API Key", type="password",
        value=st.session_state[_key_field],
        placeholder=PROVIDER_KEY_PLACEHOLDER[selected_provider], label_visibility="collapsed",
    )
    if ak:
        st.session_state[_key_field] = ak

    st.markdown("---")

    # ── NCBI credentials ──────────────────────────────────────────────────────
    st.markdown('<span class="section-label">NCBI / PubMed Credentials</span>', unsafe_allow_html=True)
    st.markdown(
    '<p>Get a free key at '
    '<a href="https://www.ncbi.nlm.nih.gov/account/" target="_blank" '
    'style="color:var(--accent2)">ncbi.nlm.nih.gov/account</a></p>',
    unsafe_allow_html=True,
)
    ncbi_email = st.text_input(
        "NCBI Email", value=st.session_state.ncbi_email,
        placeholder="your@email.com", label_visibility="visible",
    )
    if ncbi_email:
        st.session_state.ncbi_email = ncbi_email

    ncbi_key = st.text_input(
        "NCBI API Key", type="password",
        value=st.session_state.ncbi_key,
        placeholder="e.g. 73b1952d…", label_visibility="visible",
    )
    if ncbi_key:
        st.session_state.ncbi_key = ncbi_key

    st.markdown("---")

    # ── PubMed search terms ───────────────────────────────────────────────────
    st.markdown('<span class="section-label">PubMed Search Terms</span>', unsafe_allow_html=True)
    st.markdown(
    '<p class="key-hint">Comma-separated terms used to query PubMed.<br>'
    'e.g. <em>Acute Myeloid Leukemia, AML, leukemia</em></p>',
    unsafe_allow_html=True,
)
    pubmed_terms = st.text_input(
        "PubMed search terms", value=st.session_state.pubmed_terms,
        placeholder="Acute Myeloid Leukemia,leukemia",
        label_visibility="collapsed",
    )
    if pubmed_terms:
        st.session_state.pubmed_terms = pubmed_terms

    st.markdown("---")

    # ── LLM System Prompt ─────────────────────────────────────────────────────
    st.markdown('<span class="section-label">LLM System Prompt</span>', unsafe_allow_html=True)
    st.markdown(
        '<p class="key-hint">Full system prompt sent to the selected LLM before every call.<br>'
        'Set your disease focus, expert role, context , and any instructions here.</p>',
        unsafe_allow_html=True,
    )
    system_prompt_input = st.text_area(
        "System prompt",
        value=st.session_state.system_prompt,
        height=130,
        label_visibility="collapsed",
    )
    if system_prompt_input:
        st.session_state.system_prompt = system_prompt_input

    st.markdown("---")

    # ── Journal quality info ──────────────────────────────────────────────────
    n_issn  = len(HQ_ISSN_SET)
    n_eissn = len(HQ_EISSN_SET)
    n_names = len(TOP_JOURNALS_NORMALIZED)
    if n_issn > 0 or n_eissn > 0:
        st.markdown(
        f'<p class="key-hint">📋 LADDER journal list loaded ({len(_TOP_JOURNALS_LIST)} journals)</p>',
        unsafe_allow_html=True,
    )
    else:
        st.markdown(
            '<p class="key-hint" style="color:var(--amber)">⚠️ Journal list not found<br>'
            f'Place {JOURNAL_LIST_FILE} alongside the app.</p>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Session summary + export ──────────────────────────────────────────────
    if st.session_state.results:
        total  = len(st.session_state.results)
        hi     = sum(1 for r in st.session_state.results if r.get("final_conf", 0) >= 0.7)
        confl  = sum(1 for r in st.session_state.results if r.get("conflict", False))
        avg_cf = sum(r.get("final_conf", 0) for r in st.session_state.results) / total

        st.markdown('<span class="section-label">Session Summary</span>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="metrics-row">
          <div class="metric-box"><div class="metric-num">{total}</div><div class="metric-lbl">Communities</div></div>
          <div class="metric-box"><div class="metric-num">{hi}</div><div class="metric-lbl">High Conf.</div></div>
          <div class="metric-box"><div class="metric-num">{confl}</div><div class="metric-lbl">Conflicts</div></div>
        </div>
        <div class="metric-box" style="margin-bottom:12px">
          <div class="metric-num">{avg_cf:.2f}</div><div class="metric-lbl">Avg. Final Conf.</div>
        </div>
        """, unsafe_allow_html=True)

        rows = []
        for r in st.session_state.results:
            rows.append({
                "Community":                   r["community_id"],
                "Genes":                       ", ".join(r.get("genes", [])),
                "Enrichment_Pathways":         "; ".join(r.get("enrichment", [])),
                "Process_With_Enrichment":     r.get("proc_with", ""),
                "Confidence_With_Before":      r.get("conf_with", 0),
                "Confidence_With_After":       r.get("conf_with_after", 0),
                "Process_Without_Enrichment":  r.get("proc_without", ""),
                "Confidence_Without_Before":   r.get("conf_without", 0),
                "Confidence_Without_After":    r.get("conf_without_after", 0),
                "Final_Process":               r.get("final_process", ""),
                "Final_Confidence":            r.get("final_conf", 0),
                "Conflicting_Evidence":        r.get("conflict", False),
                "Conflict_Description":        r.get("conflict_desc", ""),
                "Papers_Total":                len(r.get("papers", [])),
                "Papers_Used":                 " || ".join(r.get("papers_used", [])),
                "Analysis_With_Enrichment":    r.get("analysis_with", ""),
                "Analysis_Without_Enrichment": r.get("analysis_without", ""),
                "Validation_Text":             r.get("validation_text", ""),
            })
        csv_data = pd.DataFrame(rows).to_csv(index=False)
        st.download_button(
            label="📥 Download Full Results CSV",
            data=csv_data,
            file_name=f"LADDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )

# ─── Header ──────────────────────────────────────────────────────────────────
# show first 80 chars of system prompt in the pill instead of a separate context field
sys_display = st.session_state.system_prompt[:80] + ("…" if len(st.session_state.system_prompt) > 80 else "")
st.markdown(f"""
<div class="ladder-header">
  <div class="ladder-logo"><span>L</span>ADDER</div>
  <p class="ladder-sub">
    <strong>L</strong>iterature-<strong>A</strong>ssisted
    <strong>D</strong>ual-annotation &amp;
    <strong>E</strong>vidence-based <strong>R</strong>easoning
    &ensp;·&ensp; Live PubMed Validation
  </p>
  <span class="context-pill">🧠 {_html.escape(sys_display)}</span>
</div>
""", unsafe_allow_html=True)

# ─── Step Trail ───────────────────────────────────────────────────────────────
STEPS = [
    ("📝", "Input"), ("🔬", "Enrichment"), ("🤖", "Annotation"),
    ("📚", "PubMed"), ("✅", "Validation"), ("🗂️", "Results"),
]
step = st.session_state.step
trail_html = '<div class="step-trail">'
for i, (icon, label) in enumerate(STEPS):
    cls = "done" if step > i else ("active" if step == i else "")
    trail_html += f'<div class="step-node {cls}">{icon} {label}</div>'
    if i < len(STEPS) - 1:
        trail_html += '<span class="step-arrow">›</span>'
trail_html += "</div>"
st.markdown(trail_html, unsafe_allow_html=True)

# ─── Input Panel ─────────────────────────────────────────────────────────────
if not st.session_state.results:
    st.markdown(
        '<h4 style="font-family:\'EB Garamond\',serif;font-size:1.25rem;font-weight:500;'
        'color:var(--ink);margin:0 0 0.3rem">Paste gene sets</h4>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-family:JetBrains Mono,monospace;font-size:0.78rem;color:var(--muted)'>"
        "Any of these formats work &nbsp;·&nbsp; one set per line</p>",
        unsafe_allow_html=True,
    )

    community_text = st.text_area(
        "community_input", height=220,
        placeholder=(
            "Gene Set 1: SLC19A2, SLC19A1, MIEN1, EFS, TRIM25, ASAH1, FUT8, TEAD4\n"
            "Gene Set 2: TP53, MDM2, CDKN1A, BAX, BCL2, CASP3\n"
            "\n# short forms also work:\n"
            "1: SLC19A2, SLC19A1, MIEN1\n"
            "2: TP53, MDM2, CDKN1A"
        ),
        label_visibility="collapsed",
    )

    parsed = {}
    if community_text:
        parsed = parse_communities(community_text)

    active_api_key = st.session_state[f"api_key_{st.session_state.llm_provider}"]

    c1, c2, _ = st.columns([1.2, 1.5, 3])
    run_btn = c1.button(
        "  Run Analysis", type="primary",
        disabled=not (community_text and active_api_key),
        use_container_width=True,
    )
    if parsed:
        c2.info(f"**{len(parsed)}** gene set(s) · **{sum(len(v) for v in parsed.values())}** genes total")

    if not active_api_key:
        st.warning(f"Enter your {PROVIDER_LABELS[st.session_state.llm_provider]} API key in the sidebar to proceed.")
    if not st.session_state.ncbi_email or not st.session_state.ncbi_key:
        st.info(
            "ℹ️ NCBI email and API key are not set. PubMed queries will still work but may be "
            "rate-limited. Add your credentials in the sidebar for best results."
        )

    if run_btn and parsed:
        st.session_state.step = 1
        results = run_pipeline(
            parsed,
            st.session_state.llm_provider,
            active_api_key,
            st.session_state.pubmed_terms,
            st.session_state.ncbi_email,
            st.session_state.ncbi_key,
            st.session_state.system_prompt,
        )
        st.session_state.results = results
        st.session_state.step    = 5
        st.rerun()

# ─── Results Panel ────────────────────────────────────────────────────────────
if st.session_state.results:
    rc1, rc2 = st.columns([5, 1])
    rc1.markdown(
        '<h3 style="font-family:\'EB Garamond\',serif;font-size:1.55rem;font-weight:600;'
        'color:var(--ink);margin:0 0 0.5rem">Results</h3>',
        unsafe_allow_html=True,
    )
    if rc2.button("🔄 New run", use_container_width=True):
        st.session_state.results = []
        st.session_state.step    = 0
        st.rerun()

    for result in st.session_state.results:
        comm_id      = result["community_id"]
        final_proc   = result.get("final_process", "Unknown")
        final_conf   = result.get("final_conf", 0)
        conf_color   = "#2b8a3e" if final_conf >= 0.7 else ("#e67700" if final_conf >= 0.4 else "#c92a2a")
        has_conflict = result.get("conflict", False)
        papers       = result.get("papers", [])

        exp_label = (
            f"Gene Set {comm_id}  ·  {final_proc[:55]}"
            f"{'…' if len(final_proc) > 55 else ''}  ·  {final_conf:.2f}"
        )
        with st.expander(exp_label, expanded=(len(st.session_state.results) == 1)):

            badge_html = (
                f'<span class="badge badge-paper">{len(papers)} paper{"" if len(papers) == 1 else "s"}</span> '
            )
            badge_html += (
                '<span class="badge badge-conflict">Conflict found</span>'
                if has_conflict else
                '<span class="badge badge-ok">No conflicts</span>'
            )
            st.markdown(f"""
<div class="result-head">
  <div>
    <div class="result-kicker">Gene set {_html.escape(str(comm_id))} · {len(result.get("genes", []))} genes</div>
    <div class="result-title">{_html.escape(final_proc)}</div>
  </div>
  <div class="result-score {conf_class(final_conf)}">{final_conf:.2f}<small>validated</small></div>
</div>
<div style="margin-bottom:1.1rem">{badge_html}</div>""", unsafe_allow_html=True)

            g1, g2, g3 = st.columns(3)

            with g1:
                b1, a1 = result.get("conf_with", 0), result.get("conf_with_after", 0)
                st.markdown(
                    '<div class="col-card"><div class="col-label">With enrichment</div>'
                    f'<div class="process-heading">{_html.escape(result.get("proc_with","—"))}</div>'
                    + conf_bar_html(a1, f"{b1:.2f} → {a1:.2f}", delta_icon(b1, a1)) + '</div>',
                    unsafe_allow_html=True)

            with g2:
                b2, a2 = result.get("conf_without", 0), result.get("conf_without_after", 0)
                st.markdown(
                    '<div class="col-card"><div class="col-label">Without enrichment</div>'
                    f'<div class="process-heading">{_html.escape(result.get("proc_without","—"))}</div>'
                    + conf_bar_html(a2, f"{b2:.2f} → {a2:.2f}", delta_icon(b2, a2)) + '</div>',
                    unsafe_allow_html=True)

            with g3:
                st.markdown(
                    '<div class="col-card"><div class="col-label">Final · validated</div>'
                    f'<div class="final-process {conf_class(final_conf)}">{_html.escape(final_proc)}</div>'
                    + conf_bar_html(final_conf, f"Validated confidence {final_conf:.2f}", "") + '</div>',
                    unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            t1, t2, t3, t4, t5 = st.tabs([
                "🧬 Genes & Enrichment", "📝 Analysis",
                "📚 Papers", "⚠️ Conflicts & Papers used", "🔎 Raw LLM Output",
            ])

            with t1:
                st.markdown("**Genes**")
                st.markdown(gene_chips(result.get("genes", [])), unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                enrich = result.get("enrichment", [])
                if enrich:
                    st.markdown(f"**Enrichment pathways** ({len(enrich)} total, top 12 shown)")
                    st.markdown(enrich_chips(enrich), unsafe_allow_html=True)
                else:
                    st.info("No significant enrichment pathways found.")

            with t2:
                st.markdown("##### With enrichment")
                st.markdown(result.get("analysis_with", "—"))
                st.markdown("**Reasoning:** " + result.get("reason_with", "—"))
                st.markdown("**Contributing genes:** " + result.get("genes_with", "—"))
                st.divider()
                st.markdown("##### Without enrichment")
                st.markdown(result.get("analysis_without", "—"))
                st.markdown("**Reasoning:** " + result.get("reason_without", "—"))
                st.markdown("**Contributing genes:** " + result.get("genes_without", "—"))
                st.divider()
                st.markdown("##### Validation summary")
                st.markdown(result.get("validation_text", "—"))

            with t3:
                if papers:
                    st.markdown(
                        f"**{len(papers)} paper{'' if len(papers) == 1 else 's'} sent to the LLM** — from journals on the LADDER "
                        f"journal list · sorted by number of query genes mentioned"
                    )
                    st.markdown('<div class="paper-scroll">', unsafe_allow_html=True)
                    for i, p in enumerate(papers, 1):
                        star     = ""
                        card_cls = "paper-card top-journal"
                        pmid_link = (
                            f' · <a href="https://pubmed.ncbi.nlm.nih.gov/{p["pmid"]}/" '
                            f'target="_blank" >PMID {p["pmid"]}</a>'
                            if p.get("pmid") else ""
                        )
                        genes_str = " ".join(
                            f'<span class="gene-chip">{g}</span>'
                            for g in p["genes_mentioned"]
                        ) if p["genes_mentioned"] else (
                            "<span style='color:var(--faint);font-size:0.72rem'>"
                            "no query genes in abstract</span>"
                        )
                        abs_escaped = _html.escape(p["abstract"])
                        st.markdown(f"""
<div class="{card_cls}">
  <div class="paper-title">{i}. {star}{_html.escape(p['title'])}</div>
  <div class="paper-meta">{_html.escape(p['journal'])} · {p['year']} · {_html.escape(p.get('first_author', p['authors']))} et al.{pmid_link}</div>
  <div style="margin:5px 0">{genes_str}</div>
  <details>
    <summary style="font-family:JetBrains Mono,monospace;font-size:0.72rem;color:var(--muted);cursor:pointer">
      Abstract ▾
    </summary>
    <div class="paper-abstract" style="margin-top:8px">{abs_escaped}</div>
  </details>
</div>""", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("No PubMed papers from the LADDER journal list found for this gene set.")
                    st.markdown(
                        "**Tip:** Check that your PubMed search terms match the language used in "
                        "abstracts. Try shorter or broader terms. Adding your NCBI API key in the "
                        "sidebar also prevents silent rate-limiting."
                    )

            with t4:
                if has_conflict:
                    st.error(f"**Conflict detected:** {result.get('conflict_desc', '')}")
                else:
                    st.success("No conflicting evidence found across the fetched papers.")
                papers_used = result.get("papers_used", [])
                if papers_used:
                    st.markdown("**Papers used:**")
                    for c in papers_used:
                        st.markdown(f"- {c}")
                else:
                    st.info("No papers used.")

            with t5:
                ann_text     = result.get("full_text", "— no annotation output stored —")
                val_raw_text = result.get("val_raw", "") or "— no validation output (no papers fetched) —"
                ann_escaped  = _html.escape(ann_text)
                val_escaped  = _html.escape(val_raw_text)
                st.markdown(
                    f'<div class="raw-output-label">① Annotation output</div>'
                    f'<div class="raw-output-block"><pre>{ann_escaped}</pre></div>'
                    f'<div class="raw-output-label" style="margin-top:16px">② Validation output</div>'
                    f'<div class="raw-output-block"><pre>{val_escaped}</pre></div>',
                    unsafe_allow_html=True,
                )