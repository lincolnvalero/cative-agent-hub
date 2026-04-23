#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agente Hub v3.0 — Cative Intelligence Hub"""

import streamlit as st
import os, sys, json, time, base64, subprocess, re, pathlib, requests as _requests
from datetime import datetime

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=ROOT / ".env", override=True)
except ImportError:
    pass

ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
SUPABASE_URL  = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY  = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")

AI_URL = os.environ.get("ADINSIGHTS_SUPABASE_URL", "https://zuivephnbtnmgoydcwws.supabase.co")
AI_KEY = os.environ.get("ADINSIGHTS_SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inp1aXZlcGhuYnRubWdveWRjd3dzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzM4MDA3ODAsImV4cCI6MjA4OTM3Njc4MH0.JsjgaLvldu-kAvEqds553u5ryR-vqQqYR6WJcDe3bpQ")

try:
    from supabase import create_client
    _sb = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None
    SUPABASE_OK = _sb is not None
except Exception:
    _sb = None
    SUPABASE_OK = False

_ai = None  # not used; REST calls done via requests
ADINSIGHTS_OK = bool(AI_URL and AI_KEY)

st.set_page_config(
    page_title="Agente Hub — Cative",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── ACCENT COLOR PER PAGE ────────────────────────────────────────────────────
ACCENT = {
    "home":      "#4F8CFF",
    "blueprint": "#4F8CFF",
    "roadmap":   "#A37BFF",
    "copy":      "#3DD6C0",
}

# ═══════════════════════════════════════════════════════════════════════════════
# CSS
# ═══════════════════════════════════════════════════════════════════════════════

def inject_css(page: str):
    ac = ACCENT.get(page, "#4F8CFF")
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap');

*, *::before, *::after {{ box-sizing: border-box; }}
html, body, [class*="css"], .stApp {{
  font-family: 'DM Sans', sans-serif !important;
  background: #06070A !important;
  color: #A8B0C8 !important;
  -webkit-font-smoothing: antialiased !important;
}}

/* ── hide chrome ── */
#MainMenu, footer, header, .stDeployButton,
[data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"] {{ display: none !important; }}

/* ── sidebar ── */
[data-testid="stSidebar"] {{
  background: #0B0D13 !important;
  border-right: 1px solid #161A24 !important;
  min-width: 220px !important;
  max-width: 220px !important;
}}
[data-testid="stSidebarContent"] {{ padding: 0 !important; overflow: hidden !important; }}
[data-testid="stSidebarCollapseButton"] {{
  background: transparent !important;
  border: none !important;
  color: #2A3050 !important;
}}

/* ── sidebar nav buttons: invisible overlay ── */
[data-testid="stSidebar"] .stButton {{
  margin-top: -38px !important;
  position: relative !important;
  z-index: 50 !important;
}}
[data-testid="stSidebar"] .stButton > button {{
  background: transparent !important;
  color: transparent !important;
  border: none !important;
  box-shadow: none !important;
  height: 38px !important;
  width: 100% !important;
  padding: 0 !important;
  cursor: pointer !important;
  border-radius: 0 !important;
}}
[data-testid="stSidebar"] .stButton > button:hover,
[data-testid="stSidebar"] .stButton > button:focus,
[data-testid="stSidebar"] .stButton > button:active {{
  background: transparent !important;
  color: transparent !important;
  box-shadow: none !important;
  transform: none !important;
  filter: none !important;
  outline: none !important;
}}

/* ── main container ── */
.main .block-container {{
  padding: 0 2.8rem 5rem !important;
  max-width: 1100px !important;
}}

/* ── primary buttons ── */
.stButton > button {{
  background: {ac} !important;
  color: #fff !important;
  border: none !important;
  border-radius: 8px !important;
  padding: 0.6rem 1.5rem !important;
  font-weight: 600 !important;
  font-size: .85rem !important;
  font-family: 'DM Sans', sans-serif !important;
  letter-spacing: .01em !important;
  transition: opacity 0.15s !important;
  box-shadow: none !important;
}}
.stButton > button:hover {{
  opacity: .88 !important;
  transform: none !important;
  box-shadow: none !important;
  filter: none !important;
}}

/* ── download button ── */
.stDownloadButton > button {{
  background: #10131C !important;
  color: #C8D0E8 !important;
  border: 1px solid #1E2235 !important;
  border-radius: 6px !important;
  padding: 4px 8px !important;
  font-size: .68rem !important;
  font-weight: 600 !important;
  font-family: 'IBM Plex Mono', monospace !important;
  height: auto !important;
  min-height: 0 !important;
}}
.stDownloadButton > button:hover {{
  border-color: #4A5270 !important;
  color: #E2E8F8 !important;
  background: #10131C !important;
  opacity: 1 !important;
}}

/* ── history action buttons (small ghost) ── */
[data-testid="stExpander"] .stButton > button {{
  background: #0B0D13 !important;
  color: #4A5270 !important;
  border: 1px solid #1E2235 !important;
  border-radius: 6px !important;
  padding: 3px 6px !important;
  font-size: .68rem !important;
  font-weight: 500 !important;
  height: auto !important;
  min-height: 0 !important;
}}
[data-testid="stExpander"] .stButton > button:hover {{
  color: #C8D0E8 !important;
  border-color: #4A5270 !important;
  background: #10131C !important;
}}

/* ── inputs ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
  color: #C8D0E8 !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: .875rem !important;
  padding: 10px 13px !important;
}}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {{
  border-color: {ac} !important;
  box-shadow: 0 0 0 3px {ac}20 !important;
  outline: none !important;
}}
.stTextInput label, .stTextArea label {{
  color: #4A5270 !important;
  font-size: .7rem !important;
  font-weight: 600 !important;
  letter-spacing: .08em !important;
  text-transform: uppercase !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}

/* ── select ── */
[data-baseweb="select"] > div {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
  color: #C8D0E8 !important;
  font-size: .875rem !important;
}}
[data-baseweb="select"] > div:focus-within {{
  border-color: {ac} !important;
  box-shadow: 0 0 0 3px {ac}20 !important;
}}
.stSelectbox label {{
  color: #4A5270 !important;
  font-size: .7rem !important;
  font-weight: 600 !important;
  letter-spacing: .08em !important;
  text-transform: uppercase !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}
[data-baseweb="popover"] {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
}}
[data-baseweb="menu"] {{
  background: #10131C !important;
}}
[data-baseweb="option"] {{
  background: #10131C !important;
  color: #A8B0C8 !important;
  font-size: .875rem !important;
}}
[data-baseweb="option"]:hover {{
  background: #1E2235 !important;
}}

/* ── multiselect ── */
.stMultiSelect > div > div {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
}}
.stMultiSelect label {{
  color: #4A5270 !important;
  font-size: .7rem !important;
  font-weight: 600 !important;
  letter-spacing: .08em !important;
  text-transform: uppercase !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}
[data-baseweb="tag"] {{
  background: {ac}20 !important;
  border: 1px solid {ac}40 !important;
  border-radius: 6px !important;
  color: {ac} !important;
  font-size: .72rem !important;
}}

/* ── radio ── */
.stRadio > div {{ gap: 8px !important; flex-direction: column !important; }}
.stRadio > div > label {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
  padding: 11px 15px !important;
  color: #6070A0 !important;
  font-size: .875rem !important;
  cursor: pointer !important;
  transition: border-color .15s, background .15s !important;
  width: 100% !important;
}}
.stRadio > div > label:has(input:checked) {{
  border-color: {ac} !important;
  color: #C8D0E8 !important;
  background: {ac}12 !important;
}}
.stRadio label {{ color: #6070A0 !important; font-size: .875rem !important; }}

/* ── slider ── */
.stSlider > div > div > div > div {{ background: {ac} !important; }}
[data-testid="stSliderThumb"] {{ background: {ac} !important; }}
.stSlider label {{
  color: #4A5270 !important;
  font-size: .7rem !important;
  font-weight: 600 !important;
  letter-spacing: .08em !important;
  text-transform: uppercase !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}

/* ── checkbox ── */
.stCheckbox > label {{ color: #8090B8 !important; font-size: .875rem !important; }}

/* ── progress ── */
[data-testid="stProgressBar"] > div {{ background: #161A24 !important; border-radius: 3px !important; }}
[data-testid="stProgressBar"] > div > div {{ background: {ac} !important; border-radius: 3px !important; }}
.stSpinner > div {{ border-top-color: {ac} !important; }}

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"] {{
  background: transparent !important;
  border-bottom: 1px solid #161A24 !important;
  border-radius: 0 !important;
  padding: 0 !important;
  gap: 0 !important;
}}
.stTabs [data-baseweb="tab"] {{
  background: transparent !important;
  color: #4A5270 !important;
  border-radius: 0 !important;
  font-size: .75rem !important;
  font-weight: 600 !important;
  letter-spacing: .06em !important;
  text-transform: uppercase !important;
  padding: 11px 20px !important;
  border-bottom: 2px solid transparent !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}
.stTabs [aria-selected="true"] {{
  background: transparent !important;
  color: {ac} !important;
  border-bottom: 2px solid {ac} !important;
}}
.stTabs [data-baseweb="tab-panel"] {{ padding: 24px 0 !important; }}

/* ── expander ── */
details {{ border-radius: 8px !important; overflow: hidden !important; margin-bottom: 8px !important; }}
summary {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 8px !important;
  color: #6070A0 !important;
  font-size: .8rem !important;
  padding: 11px 15px !important;
  font-family: 'DM Sans', sans-serif !important;
}}
details[open] summary {{ border-radius: 8px 8px 0 0 !important; }}
.streamlit-expanderContent {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-top: none !important;
  border-radius: 0 0 8px 8px !important;
  padding: 16px !important;
}}

/* ── metrics ── */
[data-testid="metric-container"] {{
  background: #10131C !important;
  border: 1px solid #1E2235 !important;
  border-radius: 10px !important;
  padding: 18px 16px !important;
}}
[data-testid="metric-container"] [data-testid="stMetricLabel"] {{
  color: #4A5270 !important;
  font-size: .65rem !important;
  font-weight: 600 !important;
  letter-spacing: .08em !important;
  text-transform: uppercase !important;
  font-family: 'IBM Plex Mono', monospace !important;
}}
[data-testid="metric-container"] [data-testid="stMetricValue"] {{
  color: #C8D0E8 !important;
  font-size: 1.6rem !important;
  font-weight: 700 !important;
  font-family: 'Instrument Sans', sans-serif !important;
}}

/* ── divider ── */
hr {{ border: none !important; border-top: 1px solid #161A24 !important; margin: 28px 0 !important; }}

/* ── code ── */
.stCode, code, pre {{
  background: #0B0D13 !important;
  border: 1px solid #161A24 !important;
  border-radius: 8px !important;
  color: #7080A8 !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: .74rem !important;
}}

/* ── info/success/warning overrides ── */
[data-testid="stInfo"], .stAlert {{
  border-radius: 8px !important;
  border: 1px solid #1E2235 !important;
  background: #10131C !important;
}}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def _card(content: str, accent: str = "#4F8CFF"):
    st.markdown(
        f'<div style="background:#10131C;border:1px solid #1E2235;border-left:3px solid {accent};'
        f'border-radius:10px;padding:16px 18px;margin-bottom:10px;">{content}</div>',
        unsafe_allow_html=True,
    )

def _sec(num: str, title: str, sub: str = ""):
    sub_html = f'<p style="font-size:.82rem;color:#4A5270;margin:4px 0 24px;max-width:560px;">{sub}</p>' if sub else '<div style="margin-bottom:20px;"></div>'
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
      <span style="font-family:'IBM Plex Mono',monospace;font-size:.65rem;color:#4F8CFF;opacity:.6;">{num}</span>
      <h2 style="font-family:'Instrument Sans',sans-serif;font-size:1.25rem;font-weight:700;color:#E2E8F8;letter-spacing:-.01em;line-height:1.2;margin:0 0 2px;">{title}</h2>
    </div>
    {sub_html}
    """, unsafe_allow_html=True)

def _field_label(text: str):
    st.markdown(
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.62rem;color:#4A5270;'
        f'letter-spacing:.08em;text-transform:uppercase;margin:18px 0 7px;">{text}</div>',
        unsafe_allow_html=True,
    )

def _badge(text: str, color: str = "#4F8CFF") -> str:
    return (f'<span style="background:{color}18;color:{color};border:1px solid {color}30;'
            f'padding:3px 9px;border-radius:6px;font-size:.65rem;font-weight:600;'
            f'font-family:IBM Plex Mono,monospace;letter-spacing:.04em;">{text}</span>')

def _dot(ok: bool) -> str:
    c = "#22C55E" if ok else "#EF4444"
    return f'<span style="width:7px;height:7px;background:{c};border-radius:50%;display:inline-block;margin-right:7px;box-shadow:0 0 5px {c}60;"></span>'

def _dl_btn(content, filename: str, mime: str, label_text: str, color: str = "#4F8CFF"):
    b64 = base64.b64encode(content.encode("utf-8") if isinstance(content, str) else content).decode()
    st.markdown(
        f'<a href="data:{mime};base64,{b64}" download="{filename}" style="text-decoration:none;">'
        f'<div style="display:inline-flex;align-items:center;background:{color};color:#fff;'
        f'border-radius:8px;padding:9px 20px;font-size:.8rem;font-weight:600;'
        f'cursor:pointer;font-family:DM Sans,sans-serif;letter-spacing:.01em;">'
        f'{label_text}</div></a>',
        unsafe_allow_html=True,
    )

def _info(msg: str):
    st.markdown(
        f'<div style="background:#4F8CFF0C;border:1px solid #4F8CFF25;border-radius:8px;'
        f'padding:11px 15px;color:#7EB3FF;font-size:.82rem;margin:10px 0;line-height:1.5;">{msg}</div>',
        unsafe_allow_html=True,
    )

def _warn(msg: str):
    st.markdown(
        f'<div style="background:#F0A8400C;border:1px solid #F0A84025;border-radius:8px;'
        f'padding:11px 15px;color:#F0A840;font-size:.82rem;margin:10px 0;line-height:1.5;">{msg}</div>',
        unsafe_allow_html=True,
    )

def _err(msg: str):
    st.markdown(
        f'<div style="background:#F060600C;border:1px solid #F0606025;border-radius:8px;'
        f'padding:11px 15px;color:#F06060;font-size:.82rem;margin:10px 0;line-height:1.5;">{msg}</div>',
        unsafe_allow_html=True,
    )

def _ok(msg: str):
    st.markdown(
        f'<div style="background:#3DD68C0C;border:1px solid #3DD68C25;border-radius:8px;'
        f'padding:12px 16px;color:#3DD68C;font-size:.85rem;font-weight:500;margin:12px 0;line-height:1.5;">{msg}</div>',
        unsafe_allow_html=True,
    )

def _tip(text: str, color: str = "#4F8CFF") -> str:
    """Returns inline HTML for an ℹ icon with a native tooltip (title attribute)."""
    return (
        f'<span title="{text}" style="display:inline-flex;align-items:center;justify-content:center;'
        f'width:15px;height:15px;border-radius:50%;background:{color}20;border:1px solid {color}30;'
        f'color:{color};font-size:.62rem;font-weight:700;cursor:help;'
        f'vertical-align:middle;margin-left:5px;line-height:1;">i</span>'
    )

def load_clients():
    if not SUPABASE_OK: return []
    try:
        r = _sb.table("clients").select("id,name,slug").eq("is_active", True).order("name").execute()
        return r.data or []
    except Exception:
        return []

def load_adinsights_clients() -> list:
    if not ADINSIGHTS_OK: return []
    try:
        resp = _requests.get(
            f"{AI_URL}/rest/v1/clients",
            params={
                "select": "id,company_name,segment",
                "status": "eq.ativo",
                "order": "company_name.asc",
            },
            headers={"apikey": AI_KEY, "Authorization": f"Bearer {AI_KEY}", "Accept": "application/json"},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data if isinstance(data, list) else []
        return []
    except Exception:
        return []

# ── History helpers ───────────────────────────────────────────────────────────

def _load_history(agent: str) -> list:
    p = ROOT / f"_history_{agent}.json"
    if not p.exists(): return []
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return []

def _append_history(agent: str, entry: dict):
    hist = _load_history(agent)
    hist.insert(0, {**entry, "ts": datetime.now().isoformat(timespec="seconds")})
    (ROOT / f"_history_{agent}.json").write_text(
        json.dumps(hist[:60], ensure_ascii=False, indent=2), encoding="utf-8")

def _delete_history_entry(agent: str, index: int):
    hist = _load_history(agent)
    if 0 <= index < len(hist):
        hist.pop(index)
    (ROOT / f"_history_{agent}.json").write_text(
        json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")

def _history_panel(agent: str, ac: str, on_load=None):
    hist = _load_history(agent)
    if not hist: return

    # Handle pending actions BEFORE rendering
    for i in range(len(hist)):
        if st.session_state.pop(f"hist_del_{agent}_{i}", False):
            _delete_history_entry(agent, i)
            st.rerun()
        if st.session_state.pop(f"hist_regerar_{agent}_{i}", False):
            entry = hist[i]
            if agent == "blueprint":
                st.session_state["bp_regerar_entry"] = entry
            elif agent == "roadmap":
                st.session_state["rm_regerar_entry"] = entry
            st.rerun()

    with st.expander(f"Histórico — {len(hist)} execução{'ões' if len(hist)>1 else ''}", expanded=False):
        for i, entry in enumerate(hist[:20]):
            ts    = entry.get("ts", "")[:16].replace("T", " ")
            name  = entry.get("company") or entry.get("client", "—")
            note  = entry.get("notes", "")
            rfile = entry.get("result_file", "")
            rpath = ROOT / rfile if rfile else None
            has_file = rpath and rpath.exists()

            c1, c2 = st.columns([6, 3])
            with c1:
                st.markdown(
                    f'<div style="padding:8px 0;border-bottom:1px solid #141620;">'
                    f'<span style="font-family:\'IBM Plex Mono\',monospace;font-size:.58rem;color:#3D4260;">{ts}</span>'
                    f'&nbsp;&nbsp;<span style="font-size:.82rem;color:#C8CDD8;font-weight:600;">{name}</span>'
                    + (f'&nbsp;&nbsp;<span style="font-size:.70rem;color:#3D4260;background:#10131C;'
                       f'border:1px solid #1E2235;border-radius:4px;padding:1px 6px;">{note}</span>' if note else "")
                    + '</div>',
                    unsafe_allow_html=True)
            with c2:
                btn_cols = st.columns(3)
                # Exportar
                with btn_cols[0]:
                    if has_file:
                        try:
                            content = rpath.read_text(encoding="utf-8")
                            fname = rfile.split("/")[-1] if "/" in rfile else rfile
                            st.download_button(
                                "↓ JSON",
                                data=content,
                                file_name=fname,
                                mime="application/json",
                                key=f"hist_dl_{agent}_{i}",
                                use_container_width=True,
                            )
                        except Exception:
                            st.markdown('<span style="font-size:.65rem;color:#3D4260;">sem arquivo</span>', unsafe_allow_html=True)
                    elif on_load and has_file:
                        if st.button("Abrir", key=f"hist_open_{agent}_{i}", use_container_width=True):
                            on_load(entry)
                    else:
                        st.markdown('<span style="font-size:.65rem;color:#3D4260;">—</span>', unsafe_allow_html=True)
                # Regerar
                with btn_cols[1]:
                    if agent in ("blueprint", "roadmap") and entry.get("client_id"):
                        if st.button("↺ Reg.", key=f"hist_regerar_{agent}_{i}", use_container_width=True):
                            st.session_state[f"hist_regerar_{agent}_{i}"] = True
                            st.rerun()
                # Excluir
                with btn_cols[2]:
                    if st.button("✕", key=f"hist_del_{agent}_{i}", use_container_width=True):
                        st.session_state[f"hist_del_{agent}_{i}"] = True
                        st.rerun()

def load_blueprint(client_id: str):
    if not SUPABASE_OK: return None
    try:
        r = (_sb.table("client_blueprints").select("*")
             .eq("client_id", client_id).order("created_at", desc=True).limit(1).execute())
        return r.data[0] if r.data else None
    except Exception:
        return None

def run_proc(cmd: list, timeout: int = 400) -> tuple:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(ROOT))
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT: agente excedeu o limite de tempo."
    except Exception as e:
        return False, str(e)

def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "_", text.lower())[:30]

def _exec(cmd, steps, timeout, label, on_ok):
    prog   = st.progress(0)
    status = st.empty()
    n = len(steps)
    with st.spinner(""):
        for i, s in enumerate(steps[:-1]):
            status.markdown(f'<div style="font-size:.78rem;color:#555B6E;font-family:JetBrains Mono,monospace;">[ {s} ]</div>', unsafe_allow_html=True)
            prog.progress(int((i + 1) / n * 25))
        ok, out = run_proc(cmd, timeout=timeout)
        prog.progress(100)
        status.empty()
    if ok:
        _ok(label)
        on_ok(out)
    else:
        _err("Falha na execução.")
        with st.expander("Log de erro"):
            st.code(out, language="text")

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

_ICO = {
    "home": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "blueprint": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>',
    "roadmap": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>',
    "copy": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>',
}

NAV = [
    ("home",      "Visão Geral"),
    ("blueprint", "Blueprint"),
    ("roadmap",   "Roadmap"),
    ("copy",      "Copy + Social"),
]

_NAV_ACCENT = {
    "home": "#4F8CFF",
    "blueprint": "#4F8CFF",
    "roadmap": "#A37BFF",
    "copy": "#3DD6C0",
}

def sidebar():
    page = st.session_state.get("page", "home")
    with st.sidebar:
        # ── Logo ─────────────────────────────────────────────────────────
        st.markdown("""
        <div style="padding:22px 18px 14px;border-bottom:1px solid #161A24;">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:1px;">
            <div style="width:28px;height:28px;background:linear-gradient(135deg,#4F8CFF,#A37BFF);
                        border-radius:7px;display:flex;align-items:center;justify-content:center;
                        flex-shrink:0;">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
              </svg>
            </div>
            <div>
              <div style="font-family:'Instrument Sans',sans-serif;font-size:.95rem;font-weight:700;color:#E2E8F8;line-height:1.1;">Agente Hub</div>
              <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;color:#2A3050;letter-spacing:1.2px;text-transform:uppercase;margin-top:1px;">Intelligence Hub V3</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Status ────────────────────────────────────────────────────────
        st.markdown(f"""
        <div style="padding:14px 18px 12px;border-bottom:1px solid #161A24;">
          <div style="font-family:'IBM Plex Mono',monospace;font-size:.55rem;color:#2A3050;
                      letter-spacing:1.5px;text-transform:uppercase;margin-bottom:10px;">Status</div>
          <div style="display:flex;flex-direction:column;gap:7px;">
            <div style="display:flex;align-items:center;gap:8px;">
              <div style="width:6px;height:6px;border-radius:50%;background:{'#22C55E' if bool(ANTHROPIC_KEY) else '#EF4444'};flex-shrink:0;box-shadow:0 0 5px {'#22C55E' if bool(ANTHROPIC_KEY) else '#EF4444'}60;"></div>
              <span style="font-size:.76rem;color:#4A5270;font-family:'DM Sans',sans-serif;">Anthropic API</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <div style="width:6px;height:6px;border-radius:50%;background:{'#22C55E' if ADINSIGHTS_OK else '#EF4444'};flex-shrink:0;box-shadow:0 0 5px {'#22C55E' if ADINSIGHTS_OK else '#EF4444'}60;"></div>
              <span style="font-size:.76rem;color:#4A5270;font-family:'DM Sans',sans-serif;">Ad Insights</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <div style="width:6px;height:6px;border-radius:50%;background:{'#22C55E' if SUPABASE_OK else '#4A5270'};flex-shrink:0;{'box-shadow:0 0 5px #22C55E60;' if SUPABASE_OK else ''}"></div>
              <span style="font-size:.76rem;color:#4A5270;font-family:'DM Sans',sans-serif;">Sistema Legenda</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Nav ───────────────────────────────────────────────────────────
        st.markdown('<div style="padding:16px 18px 6px;font-family:\'IBM Plex Mono\',monospace;font-size:.55rem;color:#2A3050;letter-spacing:1.5px;text-transform:uppercase;">Agentes</div>', unsafe_allow_html=True)

        for key, label in NAV:
            active = page == key
            nav_ac = _NAV_ACCENT.get(key, "#4F8CFF")
            icon   = _ICO.get(key, "")
            if active:
                st.markdown(
                    f'<div style="position:relative;margin:1px 10px;background:{nav_ac}12;'
                    f'border-radius:8px;padding:9px 13px;display:flex;align-items:center;gap:9px;">'
                    f'<div style="position:absolute;left:0;top:4px;bottom:4px;width:3px;background:{nav_ac};border-radius:0 3px 3px 0;"></div>'
                    f'<span style="color:{nav_ac};display:flex;align-items:center;">{icon}</span>'
                    f'<span style="font-family:\'DM Sans\',sans-serif;font-size:.82rem;font-weight:600;color:#E2E8F8;">{label}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div style="position:relative;margin:1px 10px;border-radius:8px;'
                    f'padding:9px 13px;display:flex;align-items:center;gap:9px;">'
                    f'<span style="color:#2A3050;display:flex;align-items:center;">{icon}</span>'
                    f'<span style="font-family:\'DM Sans\',sans-serif;font-size:.82rem;font-weight:400;color:#4A5270;">{label}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            if st.button(label, key=f"nav_{key}", use_container_width=True):
                st.session_state["page"] = key
                st.rerun()

        # ── Footer ────────────────────────────────────────────────────────
        st.markdown("""
        <div style="position:fixed;bottom:0;left:0;width:220px;
                    border-top:1px solid #161A24;background:#0B0D13;">
          <div style="padding:12px 18px;display:flex;align-items:center;gap:10px;">
            <div style="width:28px;height:28px;background:linear-gradient(135deg,#4F8CFF22,#A37BFF22);
                        border:1px solid #2A3050;border-radius:50%;display:flex;align-items:center;
                        justify-content:center;flex-shrink:0;">
              <span style="font-family:'DM Sans',sans-serif;font-size:.65rem;font-weight:700;color:#4F8CFF;">C</span>
            </div>
            <div>
              <div style="font-family:'DM Sans',sans-serif;font-size:.78rem;font-weight:600;color:#C8D0E8;">Cative</div>
              <div style="font-family:'IBM Plex Mono',monospace;font-size:.52rem;color:#2A3050;letter-spacing:.5px;">Agência</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HOME
# ═══════════════════════════════════════════════════════════════════════════════

def page_home():
    # Page hero
    st.markdown("""
    <div style="background:linear-gradient(180deg,#4F8CFF08 0%,transparent 100%);
                border-bottom:1px solid #4F8CFF18;margin:-0px -2.8rem 36px;
                padding:32px 2.8rem 28px;">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:.6rem;color:#4F8CFF;
                  letter-spacing:.15em;text-transform:uppercase;margin-bottom:12px;opacity:.7;">
        Cative Intelligence Hub
      </div>
      <h1 style="font-family:'Instrument Sans',sans-serif;font-size:2rem;font-weight:700;
                 color:#E2E8F8;letter-spacing:-.02em;line-height:1.15;margin:0 0 10px;">
        Central de Agentes IA
      </h1>
      <p style="font-size:.88rem;color:#4A5270;max-width:520px;line-height:1.7;margin:0;">
        Blueprints estratégicos, roadmaps operacionais e criativos MPV — alimentado por Claude Sonnet.
      </p>
    </div>
    """, unsafe_allow_html=True)

    agents = [
        ("blueprint", "01", "Blueprint Agent", "#4F8CFF",
         "Diagnóstico estratégico completo lendo os dados do cliente no Ad Insights.",
         ["Schwartz", "Jung", "SWOT", "Sharp", "KPIs"]),
        ("roadmap", "02", "Roadmap Agent", "#A37BFF",
         "Plano operacional trimestral com squads, OKRs e Grand Slam Offer.",
         ["7 Squads", "OKRs", "Timeline", "Grand Slam"]),
        ("copy", "03", "Copy + Social Hub", "#3DD6C0",
         "Criativos MPV via 5 camadas: anúncios, posts, landing page e VSL.",
         ["Paid Ads", "Social", "LP", "VSL", "QC 10-pt"]),
    ]

    cols = st.columns(3, gap="medium")
    for col, (key, num, title, color, desc, tags) in zip(cols, agents):
        with col:
            tags_html = " ".join(
                f'<span style="background:{color}18;color:{color};border:1px solid {color}28;'
                f'padding:3px 8px;border-radius:6px;font-size:.62rem;font-weight:600;'
                f'font-family:IBM Plex Mono,monospace;">{t}</span>' for t in tags
            )
            st.markdown(f"""
            <div style="background:#10131C;border:1px solid #1E2235;border-top:2px solid {color};
                        border-radius:12px;padding:22px 20px 18px;margin-bottom:10px;
                        transition:border-color .2s;">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
                <div style="width:32px;height:32px;background:{color}18;border-radius:8px;
                            display:flex;align-items:center;justify-content:center;">
                  <span style="font-family:'IBM Plex Mono',monospace;font-size:.65rem;
                               font-weight:700;color:{color};">{num}</span>
                </div>
                <div style="font-family:'Instrument Sans',sans-serif;font-size:1rem;font-weight:700;
                            color:#E2E8F8;letter-spacing:-.01em;">{title}</div>
              </div>
              <div style="font-size:.82rem;color:#4A5270;line-height:1.65;margin-bottom:16px;">{desc}</div>
              <div style="display:flex;flex-wrap:wrap;gap:5px;">{tags_html}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Acessar →", key=f"home_go_{key}", use_container_width=True):
                st.session_state["page"] = key
                st.rerun()

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    clients_n = len(load_adinsights_clients())
    c1, c2, c3, c4 = st.columns(4)
    api_status_color = "#3DD68C" if ANTHROPIC_KEY else "#F06060"
    db_status_color  = "#3DD68C" if ADINSIGHTS_OK else "#F06060"
    items = [
        ("API Anthropic", "Online" if ANTHROPIC_KEY else "Offline", api_status_color),
        ("Ad Insights", "Conectado" if ADINSIGHTS_OK else "Offline", db_status_color),
        ("Clientes Ativos", str(clients_n) if clients_n else "—", "#4F8CFF"),
        ("Agentes", "3", "#A37BFF"),
    ]
    for col, (lbl, val, vc) in zip([c1, c2, c3, c4], items):
        with col:
            st.markdown(
                f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:16px 15px;">'
                f'<div style="font-family:IBM Plex Mono,monospace;font-size:.6rem;color:#4A5270;'
                f'letter-spacing:.08em;text-transform:uppercase;margin-bottom:10px;">{lbl}</div>'
                f'<div style="font-family:Instrument Sans,sans-serif;font-size:1.5rem;font-weight:700;color:{vc};">{val}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

# ═══════════════════════════════════════════════════════════════════════════════
# BLUEPRINT
# ═══════════════════════════════════════════════════════════════════════════════

def page_blueprint():
    _page_header("01", "Blueprint Agent", "#4F8CFF",
                 "Diagnóstico estratégico completo — lê os dados do cliente no Ad Insights e gera análise profunda via Claude.")

    _history_panel("blueprint", "#4F8CFF")

    col_f, col_i = st.columns([3, 2], gap="large")
    with col_f:
        _field_label("Cliente")
        st.markdown('<div style="font-size:.75rem;color:#4A5270;margin:-10px 0 12px;line-height:1.5;">Selecione o cliente ativo na plataforma.</div>', unsafe_allow_html=True)
        ai_clients = load_adinsights_clients()
        if ai_clients:
            sel = st.selectbox("Cliente", range(len(ai_clients)),
                               format_func=lambda i: ai_clients[i]["company_name"], key="bp_sel")
            client = ai_clients[sel]; cid = client["id"]
            client_name = client["company_name"]
            if client.get("segment"):
                st.markdown(_badge(client["segment"], "#4F8CFF"), unsafe_allow_html=True)
        elif not ADINSIGHTS_OK:
            _warn("Plataforma Ad Insights indisponível — verifique as configurações no .env")
            cid = st.text_input("Client ID (UUID)", key="bp_uuid", placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")
            client_name = (cid[:8]+"...") if cid else "—"
            client = {}
        else:
            _warn("Nenhum cliente ativo encontrado.")
            cid = ""; client_name = "—"; client = {}

        st.markdown(
            f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.62rem;color:#4A5270;'
            f'letter-spacing:.08em;text-transform:uppercase;margin:18px 0 0;">'
            f'Destino{_tip("Salvar: o blueprint fica disponível para gerar Roadmap e Copy automaticamente. Somente visualizar: exibe o resultado mas não armazena nada.")}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="font-size:.75rem;color:#4A5270;margin:4px 0 12px;line-height:1.5;">Escolha se o blueprint deve ser armazenado ou apenas visualizado.</div>', unsafe_allow_html=True)
        mode        = st.radio("Destino bp", ["Salvar e compartilhar", "Somente visualizar"], key="bp_mode")
        export_only = mode == "Somente visualizar"
        if export_only:
            _info("Blueprint exibido na tela — nenhum dado será armazenado.")
        else:
            _info("Blueprint salvo e disponível para gerar Roadmap e Copy automaticamente.")

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        go = st.button("Gerar Blueprint", type="primary", use_container_width=True, key="bp_run")

    with col_i:
        _info_sidebar("O que o blueprint entrega", [
            "Nível de consciência do público (Schwartz)",
            "Arquétipos de marca (Jung)",
            "Prisma de identidade (Kapferer)",
            "Ativos distintivos (Byron Sharp)",
            "SWOT + posicionamento",
            "KPIs recomendados",
        ], "#4F8CFF")
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        _info_sidebar("Fontes de dados utilizadas", [
            "Briefing do cliente",
            "Métricas de performance",
            "Histórico de campanhas",
            "Simulações MPV",
            "Análise de concorrentes",
            "Insights dos analistas",
        ], "#1C1E2A")

    # Handle "Regerar" from history
    regerar = st.session_state.pop("bp_regerar_entry", None)
    if regerar and regerar.get("client_id"):
        _info(f"Regerando blueprint de **{regerar.get('client', '')}** — clique em Gerar Blueprint.")
        # Pre-select the client in the selectbox by storing its index
        for idx, c in enumerate(ai_clients if ai_clients else []):
            if c["id"] == regerar["client_id"]:
                st.session_state["bp_sel"] = idx
                break

    if go:
        if not cid: _err("Selecione ou informe um cliente."); return
        cmd = [sys.executable, str(ROOT / "blueprint_agent.py"), "--client-id", str(cid),
               "--client-name", client_name]
        if client.get("segment"): cmd += ["--client-segment", client["segment"]]
        if export_only: cmd.append("--dry-run")
        def on_ok(out, _cid=cid, _name=client_name, _exp=export_only, _seg=client.get("segment","")):
            bp_parsed = None
            for line in out.splitlines():
                if line.startswith("BLUEPRINT_JSON_RESULT:"):
                    try:
                        bp_parsed = json.loads(line[len("BLUEPRINT_JSON_RESULT:"):])
                    except Exception:
                        pass
                    break
            clean_log = "\n".join(l for l in out.splitlines() if not l.startswith("BLUEPRINT_JSON_RESULT:"))
            if _exp:
                _info("Blueprint exibido — nenhum dado armazenado.")
            with st.expander("Log de execução"): st.code(clean_log, language="text")
            # Save result file for download
            result_file = ""
            if bp_parsed:
                fname = f"_result_blueprint_{slug(_name)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    (ROOT / fname).write_text(json.dumps(bp_parsed, ensure_ascii=False, indent=2), encoding="utf-8")
                    result_file = fname
                except Exception:
                    pass
            _append_history("blueprint", {
                "client": _name, "client_id": _cid,
                "client_segment": _seg,
                "notes": "somente visualizar" if _exp else "salvo",
                "result_file": result_file,
            })
            if bp_parsed:
                _show_blueprint(bp_parsed, _name)
        _exec(cmd, ["Conectando ao Ad Insights...", "Analisando com Claude...", "Finalizando..."],
              360, f"Blueprint gerado — {client_name}", on_ok)


def _esc(text) -> str:
    if not isinstance(text, str): text = str(text)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def _xtext(x) -> str:
    """Extract readable text from a SWOT/list item that may be a dict or string."""
    if isinstance(x, dict):
        return x.get("text", x.get("label", x.get("description", x.get("suggestion", ""))))
    return str(x) if x else ""

def _bp_kv(label: str, value, tooltip: str = "", color: str = "#4F8CFF"):
    tip_html = (f'<span title="{tooltip}" style="display:inline-flex;align-items:center;'
                f'justify-content:center;width:14px;height:14px;border-radius:50%;'
                f'background:{color}20;border:1px solid {color}30;color:{color};'
                f'font-size:.58rem;font-weight:700;cursor:help;vertical-align:middle;'
                f'margin-left:5px;line-height:1;">i</span>') if tooltip else ""
    val_str = _esc(str(value)) if value else "—"
    return (
        f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;'
        f'padding:16px 20px;min-height:80px;">'
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4A5270;'
        f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px;">{_esc(label)}{tip_html}</div>'
        f'<div style="font-family:\'Instrument Sans\',sans-serif;font-size:1.4rem;font-weight:700;'
        f'color:{color};line-height:1.1;">{val_str}</div>'
        f'</div>'
    )

def _bp_list_card(title: str, items: list, color: str, tip: str = ""):
    tip_html = (f'<span title="{tip}" style="display:inline-flex;align-items:center;'
                f'justify-content:center;width:14px;height:14px;border-radius:50%;'
                f'background:{color}20;border:1px solid {color}30;color:{color};'
                f'font-size:.58rem;font-weight:700;cursor:help;vertical-align:middle;'
                f'margin-left:6px;line-height:1;">i</span>') if tip else ""
    rows = "".join(
        f'<div style="display:flex;align-items:flex-start;gap:8px;padding:5px 0;'
        f'border-bottom:1px solid #161A24;">'
        f'<span style="color:{color};font-size:.7rem;margin-top:2px;flex-shrink:0;">▸</span>'
        f'<span style="font-size:.82rem;color:#A8B0C8;line-height:1.5;">{_esc(_xtext(x))}</span>'
        f'</div>'
        for x in items if x
    )
    return (
        f'<div style="background:#10131C;border:1px solid #1E2235;border-left:3px solid {color};'
        f'border-radius:10px;padding:18px 20px;height:100%;">'
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:{color};'
        f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px;">{_esc(title)}{tip_html}</div>'
        f'{rows or "<span style=\'font-size:.78rem;color:#3D4260;\'>Sem dados</span>"}'
        f'</div>'
    )

def _bp_text_card(text: str, color: str = "#4F8CFF"):
    return (
        f'<div style="background:{color}08;border:1px solid {color}20;border-radius:10px;'
        f'padding:16px 20px;font-size:.85rem;color:#A8B0C8;line-height:1.7;">'
        f'{_esc(text)}</div>'
    )

def _show_blueprint(bp, name):
    raw = bp.get("content", bp.get("payload", {}))
    if isinstance(raw, str):
        try: raw = json.loads(raw)
        except: raw = {}

    # ── Header ──────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="margin:20px 0 24px;">
      <div style="font-family:'Instrument Sans',sans-serif;font-size:1.3rem;font-weight:700;
                  color:#E2E8F8;letter-spacing:-.01em;margin-bottom:4px;">
        Blueprint Estratégico — {_esc(name)}
      </div>
      <div style="font-size:.8rem;color:#4A5270;line-height:1.5;">
        Diagnóstico completo gerado por IA. Passe o mouse nos ícones <span style="background:#4F8CFF20;
        border:1px solid #4F8CFF30;border-radius:50%;padding:0 4px;font-size:.65rem;color:#4F8CFF;">i</span>
        para entender cada metodologia.
      </div>
    </div>
    """, unsafe_allow_html=True)

    tabs = st.tabs(["Consciência", "Arquétipos", "SWOT", "KPIs", "Posicionamento"])

    # ── Tab 1: Nível de Consciência (Schwartz) ───────────────────────────────
    with tabs[0]:
        lv = raw.get("awareness_level_estimate", {})
        if not isinstance(lv, dict): lv = {}
        level = lv.get("level", "—")
        lv_name = lv.get("name", "—")
        lv_desc = lv.get("description", "")
        diag = raw.get("diagnosis", "")

        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.markdown(_bp_kv(
                "Nível de Consciência",
                level,
                tooltip="Escala de Eugene Schwartz (1–5): 1=Sem consciência do problema, 2=Consciente do problema, 3=Consciente da solução (Solution-Aware), 4=Consciente do produto, 5=Mais consciente (pronto para comprar).",
                color="#4F8CFF",
            ), unsafe_allow_html=True)
        with c2:
            st.markdown(_bp_kv(
                "Classificação Schwartz",
                lv_name,
                tooltip="Nome do estágio de consciência. Define o tom da comunicação: quanto mais baixo o nível, mais educativo e narrativo deve ser o conteúdo. Nível 3 = público conhece soluções genéricas mas não a sua marca especificamente.",
                color="#4F8CFF",
            ), unsafe_allow_html=True)

        if lv_desc:
            st.markdown(f'<div style="font-size:.84rem;color:#6878A0;margin:14px 0 10px;line-height:1.6;">{_esc(lv_desc)}</div>', unsafe_allow_html=True)
        if diag:
            st.markdown(_bp_text_card(diag, "#4F8CFF"), unsafe_allow_html=True)

    # ── Tab 2: Arquétipos & Prisma ───────────────────────────────────────────
    with tabs[1]:
        archetypes = raw.get("brand_archetypes", [])
        prism = raw.get("brand_identity_prism", {})
        if not isinstance(prism, dict): prism = {}

        if archetypes:
            arc_html = ""
            for a in archetypes[:3]:
                if not isinstance(a, dict): continue
                label  = a.get("archetype", a.get("name", ""))
                reason = a.get("reason", a.get("tone", ""))
                arc_html += (
                    f'<div style="background:#10131C;border:1px solid #1E2235;border-left:3px solid #A37BFF;'
                    f'border-radius:10px;padding:14px 18px;margin-bottom:10px;">'
                    f'<div style="font-family:\'Instrument Sans\',sans-serif;font-size:.95rem;font-weight:700;'
                    f'color:#C8D0E8;margin-bottom:4px;">{_esc(label)}</div>'
                    f'<div style="font-size:.8rem;color:#6070A0;line-height:1.5;">{_esc(reason)}</div>'
                    f'</div>'
                )
            tip_arc = "Arquétipos de Jung aplicados à marca: 12 perfis de personalidade que moldam como a marca comunica, se relaciona e se diferencia. Ex: Herói (Nike), Sábio (Google), Cuidador (Johnson), Criador (Lego)."
            st.markdown(
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#A37BFF;'
                f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px;">'
                f'Arquétipos de Marca{_tip(tip_arc, "#A37BFF")}</div>'
                + arc_html,
                unsafe_allow_html=True,
            )

        if prism:
            prism_labels = {
                "physique": "Físico", "personality": "Personalidade",
                "culture": "Cultura", "relationship": "Relação",
                "reflection": "Reflexo", "self_image": "Autoimagem",
            }
            rows_html = "".join(
                f'<div style="display:flex;gap:12px;align-items:flex-start;padding:8px 0;border-bottom:1px solid #161A24;">'
                f'<div style="min-width:100px;font-family:\'IBM Plex Mono\',monospace;font-size:.65rem;'
                f'color:#A37BFF;text-transform:uppercase;letter-spacing:.06em;margin-top:2px;">'
                f'{prism_labels.get(k.lower(), k.capitalize())}</div>'
                f'<div style="font-size:.83rem;color:#A8B0C8;line-height:1.5;">{_esc(str(v))}</div>'
                f'</div>'
                for k, v in prism.items() if v and str(v).lower() not in ("nao identificado", "não identificado", "n/a", "")
            )
            tip_prism = "Prisma de Kapferer: 6 facetas que definem a identidade de marca. Físico=aparência visual, Personalidade=tom de voz, Cultura=valores da empresa, Relação=como se conecta ao cliente, Reflexo=como o cliente se vê ao usar a marca, Autoimagem=o que o cliente sente internamente."
            if rows_html:
                st.markdown(
                    f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:18px 20px;margin-top:16px;">'
                    f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#A37BFF;'
                    f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:14px;">'
                    f'Prisma de Identidade{_tip(tip_prism, "#A37BFF")}</div>'
                    + rows_html + '</div>',
                    unsafe_allow_html=True,
                )

    # ── Tab 3: SWOT ──────────────────────────────────────────────────────────
    with tabs[2]:
        swot_tip = "Análise SWOT: Forças e Fraquezas são internas (o que a empresa controla), Oportunidades e Ameaças são externas (mercado e concorrência). Serve de base para decisões estratégicas."
        st.markdown(
            f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4A5270;'
            f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:16px;">'
            f'Análise SWOT{_tip(swot_tip, "#4F8CFF")}</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.markdown(_bp_list_card("Forças", raw.get("strengths", [])[:6], "#3DD68C"), unsafe_allow_html=True)
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            st.markdown(_bp_list_card("Oportunidades", raw.get("opportunities", [])[:6], "#4F8CFF"), unsafe_allow_html=True)
        with c2:
            st.markdown(_bp_list_card("Fraquezas", raw.get("weaknesses", [])[:6], "#F0A840"), unsafe_allow_html=True)
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            st.markdown(_bp_list_card("Ameaças", raw.get("threats", [])[:6], "#F06060"), unsafe_allow_html=True)

    # ── Tab 4: KPIs ──────────────────────────────────────────────────────────
    with tabs[3]:
        kpis_d = raw.get("kpis", {})
        if not isinstance(kpis_d, dict): kpis_d = {}
        monthly_trend = raw.get("monthly_trend", []) or []
        meta_cmp = raw.get("meta_comparison") or {}
        if not isinstance(meta_cmp, dict): meta_cmp = {}
        assets = raw.get("distinctive_assets_suggestions", []) or []

        avg_cpl    = kpis_d.get("avg_cpl", 0) or 0
        avg_roas   = kpis_d.get("avg_roas", 0) or 0
        avg_ctr    = kpis_d.get("avg_ctr", 0) or 0
        total_spend= kpis_d.get("total_spend", 0) or 0
        total_leads= kpis_d.get("total_conversions", 0) or 0
        months_n   = kpis_d.get("months_analyzed", 0) or 0
        plats      = kpis_d.get("platforms", []) or []
        pb         = kpis_d.get("platform_breakdown", {}) or {}

        # ── 1. Top KPI cards (estilo Intelligence360 Performance) ────────────
        PLAT_COLORS = {"meta": "#4F8CFF", "google": "#3DD68C", "tiktok": "#F0A840",
                       "linkedin": "#A37BFF", "pinterest": "#F06060"}

        def _kpi_card(label, value, color, tip=""):
            _tip_span = (f'<span title="{tip}" style="cursor:help;font-size:.55rem;color:{color}60;'
                         f'margin-left:3px;vertical-align:middle;">ⓘ</span>') if tip else ""
            return (
                f'<div style="background:#10131C;border:1px solid #1E2235;border-top:2px solid {color};'
                f'border-radius:10px;padding:14px 16px;">'
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.55rem;color:#4A5270;'
                f'letter-spacing:.08em;text-transform:uppercase;margin-bottom:10px;white-space:nowrap;">'
                f'{_esc(label)}{_tip_span}</div>'
                f'<div style="font-family:\'Instrument Sans\',sans-serif;font-size:1.45rem;font-weight:700;'
                f'color:{color};line-height:1;">{_esc(str(value))}</div>'
                f'</div>'
            )

        c1, c2, c3, c4, c5, c6 = st.columns(6, gap="small")
        with c1:
            st.markdown(_kpi_card("Investimento Total",
                f"R$ {total_spend:,.0f}".replace(",", "."), "#A37BFF",
                "Soma do investimento em tráfego pago no período analisado"), unsafe_allow_html=True)
        with c2:
            st.markdown(_kpi_card("Total de Leads",
                f"{total_leads:,}".replace(",", "."), "#3DD6C0",
                "Total de leads ou conversões captados no período"), unsafe_allow_html=True)
        with c3:
            st.markdown(_kpi_card("CPL Médio",
                f"R$ {avg_cpl:.0f}", "#4F8CFF",
                "Custo por Lead: investimento ÷ leads. Quanto menor, melhor. Varia por segmento."), unsafe_allow_html=True)
        with c4:
            st.markdown(_kpi_card("CTR Médio",
                f"{avg_ctr:.2f}%", "#F0A840",
                "Click-Through Rate: cliques ÷ impressões × 100. Mede a relevância dos criativos."), unsafe_allow_html=True)
        with c5:
            st.markdown(_kpi_card("ROAS Médio",
                f"{avg_roas:.1f}x", "#3DD68C",
                "Return on Ad Spend: para cada R$1 investido, retorna R$X. E-commerce saudável: 3–4x; Serviços: 2–3x."), unsafe_allow_html=True)
        with c6:
            st.markdown(_kpi_card("Meses Analisados",
                str(months_n), "#6878A0",
                "Quantidade de meses de dados históricos. Mais meses = diagnóstico mais confiável."), unsafe_allow_html=True)

        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        # ── 2. Platform breakdown (winners + detalhe por plataforma) ─────────
        if pb:
            items_pb = list(pb.items())
            # Best performers
            def _best(key, fn=max, fallback=0):
                valid = [(p, d) for p, d in items_pb if (d.get(key) or 0) > 0]
                return fn(valid, key=lambda x: x[1].get(key, 0)) if valid else None

            winners = [
                ("MENOR CPL",   min([(p,d) for p,d in items_pb if d.get("cpl",0)>0], key=lambda x: x[1]["cpl"], default=None),    lambda d: f"R$ {d.get('cpl',0):.0f}"),
                ("MAIOR ROAS",  _best("avg_roas"),    lambda d: f"{d.get('avg_roas',0):.1f}x"),
                ("MAIS LEADS",  _best("total_leads"), lambda d: f"{d.get('total_leads',0):,}".replace(",",".")),
                ("MAIOR CTR",   _best("ctr"),         lambda d: f"{d.get('ctr',0):.2f}%"),
            ]
            w_cols = st.columns(4, gap="small")
            for col, (wlabel, plat_item, fmt_fn) in zip(w_cols, winners):
                with col:
                    if plat_item:
                        pname, pdata = plat_item
                        dot_c = PLAT_COLORS.get(pname.lower(), "#4A5270")
                        st.markdown(
                            f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:12px 14px;">'
                            f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.52rem;color:#4A5270;'
                            f'letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px;">{_esc(wlabel)}</div>'
                            f'<div style="display:flex;align-items:center;gap:7px;">'
                            f'<div style="width:8px;height:8px;border-radius:50%;background:{dot_c};flex-shrink:0;"></div>'
                            f'<div style="font-family:\'Instrument Sans\',sans-serif;font-size:.95rem;font-weight:700;color:#C8D0E8;">'
                            f'{_esc(pname.upper())} ADS</div></div>'
                            f'<div style="font-size:.78rem;color:{dot_c};margin-top:4px;font-weight:600;">{_esc(fmt_fn(pdata))}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

            # Per-platform detail cards
            p_cols = st.columns(max(len(pb), 1), gap="medium")
            for col, (pname, pdata) in zip(p_cols, pb.items()):
                with col:
                    dot_c = PLAT_COLORS.get(pname.lower(), "#4A5270")
                    rows_h = "".join(
                        f'<div style="display:flex;justify-content:space-between;align-items:center;'
                        f'padding:6px 0;border-bottom:1px solid #161A24;">'
                        f'<span style="font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#4A5270;'
                        f'text-transform:uppercase;letter-spacing:.06em;">{lbl}</span>'
                        f'<span style="font-size:.82rem;color:{vc};font-weight:600;">{val}</span></div>'
                        for lbl, val, vc in [
                            ("Investimento", f"R$ {pdata.get('spend',0):,.0f}".replace(",","."), "#A37BFF"),
                            ("Leads",        f"{pdata.get('total_leads',0):,}".replace(",","."), "#3DD6C0"),
                            ("CPL",          f"R$ {pdata.get('cpl',0):.0f}", "#4F8CFF"),
                            ("ROAS",         f"{pdata.get('avg_roas',0):.1f}x", "#3DD68C"),
                            ("CTR",          f"{pdata.get('ctr',0):.2f}%", "#F0A840"),
                        ]
                    )
                    st.markdown(
                        f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:16px 18px;">'
                        f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">'
                        f'<div style="width:10px;height:10px;border-radius:50%;background:{dot_c};"></div>'
                        f'<div style="font-family:\'Instrument Sans\',sans-serif;font-size:.9rem;font-weight:700;'
                        f'color:#C8D0E8;">{_esc(pname.upper())} ADS</div></div>'
                        f'{rows_h}</div>',
                        unsafe_allow_html=True,
                    )

            st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        elif plats:
            plat_badges = " ".join(
                f'<span style="background:{PLAT_COLORS.get(p.lower(),"#4F8CFF")}18;'
                f'color:{PLAT_COLORS.get(p.lower(),"#4F8CFF")};'
                f'border:1px solid {PLAT_COLORS.get(p.lower(),"#4F8CFF")}30;'
                f'padding:3px 10px;border-radius:6px;font-size:.72rem;'
                f'font-family:IBM Plex Mono,monospace;">{_esc(p.upper())}</span>'
                for p in plats
            )
            st.markdown(
                f'<div style="margin-bottom:20px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;">'
                f'<span style="font-family:IBM Plex Mono,monospace;font-size:.6rem;color:#4A5270;'
                f'letter-spacing:.08em;text-transform:uppercase;">Plataformas</span>{plat_badges}</div>',
                unsafe_allow_html=True,
            )

        # ── 3. Evolução Mensal ───────────────────────────────────────────────
        if monthly_trend:
            tip_monthly = "Evolução mês a mês dos principais indicadores. Permite identificar sazonalidade, tendências de melhora ou piora e o impacto de otimizações ao longo do tempo."
            st.markdown(
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4A5270;'
                f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px;">'
                f'Evolução Mensal{_tip(tip_monthly, "#4F8CFF")}</div>',
                unsafe_allow_html=True,
            )
            # HTML bar chart for spend per month
            max_spend = max((m.get("spend", 0) or 0 for m in monthly_trend), default=1) or 1
            bars_html = ""
            for m in monthly_trend[-12:]:
                pct = min(int((m.get("spend", 0) or 0) / max_spend * 100), 100)
                cpl_v = m.get("cpl", 0) or 0
                cpl_c = "#3DD68C" if cpl_v < avg_cpl else "#F06060"
                bars_html += (
                    f'<div style="display:flex;align-items:center;gap:10px;padding:5px 0;border-bottom:1px solid #161A24;">'
                    f'<div style="width:52px;font-family:IBM Plex Mono,monospace;font-size:.62rem;color:#4A5270;flex-shrink:0;">'
                    f'{_esc(str(m.get("month",""))[-5:])}</div>'
                    f'<div style="flex:1;background:#161A24;border-radius:3px;height:14px;overflow:hidden;">'
                    f'<div style="background:#A37BFF;height:100%;width:{pct}%;border-radius:3px;"></div></div>'
                    f'<div style="width:80px;text-align:right;font-size:.75rem;color:#A37BFF;font-weight:600;">'
                    f'R$ {(m.get("spend",0) or 0):,.0f}'.replace(",",".")+'</div>'
                    f'<div style="width:55px;text-align:right;font-size:.75rem;color:#3DD6C0;">'
                    f'{(m.get("conversions",0) or 0):,}'.replace(",",".")+'</div>'
                    f'<div style="width:55px;text-align:right;font-size:.75rem;color:{cpl_c};">'
                    f'R$ {cpl_v:.0f}</div>'
                    f'<div style="width:40px;text-align:right;font-size:.75rem;color:#3DD68C;">'
                    f'{(m.get("roas",0) or 0):.1f}x</div>'
                    f'</div>'
                )
            header_html = (
                f'<div style="display:flex;align-items:center;gap:10px;padding:4px 0 8px;'
                f'border-bottom:2px solid #1E2235;margin-bottom:2px;">'
                f'<div style="width:52px;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;">MÊS</div>'
                f'<div style="flex:1;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;text-transform:uppercase;">Investimento</div>'
                f'<div style="width:80px;text-align:right;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;">R$</div>'
                f'<div style="width:55px;text-align:right;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;">LEADS</div>'
                f'<div style="width:55px;text-align:right;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;">CPL</div>'
                f'<div style="width:40px;text-align:right;font-family:IBM Plex Mono,monospace;font-size:.55rem;color:#2A3050;">ROAS</div>'
                f'</div>'
            )
            st.markdown(
                f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:16px 18px;">'
                + header_html + bars_html + '</div>',
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        # ── 4. Meta vs Realidade ─────────────────────────────────────────────
        if meta_cmp:
            meta_rows = []
            cpl_a = meta_cmp.get("cpl_actual", 0) or 0
            cpl_m = meta_cmp.get("cpl_meta", 0) or 0
            if cpl_m > 0:
                cpl_ok = cpl_a <= cpl_m
                cpl_pct_diff = round(abs((cpl_a - cpl_m) / cpl_m * 100), 1) if cpl_m else 0
                cpl_bar = min(int(cpl_a / cpl_m * 100), 150)
                meta_rows.append(("CPL", f"R$ {cpl_a:.0f}", f"R$ {cpl_m:.0f}", cpl_ok,
                                   f"{'↓' if cpl_ok else '↑'} {cpl_pct_diff:.0f}% {'abaixo' if cpl_ok else 'acima'} da meta",
                                   cpl_bar))
            roas_a = meta_cmp.get("roas_actual", 0) or 0
            roas_m = meta_cmp.get("roas_meta", 0) or 0
            if roas_m > 0:
                roas_ok = roas_a >= roas_m
                roas_pct_diff = round(abs((roas_a - roas_m) / roas_m * 100), 1) if roas_m else 0
                roas_bar = min(int(roas_a / roas_m * 100), 100)
                meta_rows.append(("ROAS", f"{roas_a:.1f}x", f"{roas_m:.1f}x", roas_ok,
                                   f"{'↑' if roas_ok else '↓'} {roas_pct_diff:.0f}% {'acima' if roas_ok else 'abaixo'} da meta",
                                   roas_bar))
            if meta_rows:
                tip_meta = "Comparação entre metas do MPV Simulation e a performance real. Verde = abaixo da meta (bom para CPL); Vermelho = acima da meta."
                st.markdown(
                    f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4A5270;'
                    f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px;">'
                    f'Meta vs Realidade{_tip(tip_meta, "#F0A840")}</div>',
                    unsafe_allow_html=True,
                )
                mr_parts = []
                for lbl, actual, target, ok, note, bar_pct in meta_rows:
                    c = "#3DD68C" if ok else "#F06060"
                    mr_parts.append(
                        f'<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #161A24;">'
                        f'<div style="width:40px;font-family:IBM Plex Mono,monospace;font-size:.6rem;color:#4A5270;text-transform:uppercase;">{lbl}</div>'
                        f'<div style="width:70px;font-size:.9rem;font-weight:700;color:{c};">{actual}</div>'
                        f'<div style="width:70px;font-size:.78rem;color:#4A5270;">{target} meta</div>'
                        f'<div style="flex:1;background:#161A24;border-radius:3px;height:8px;">'
                        f'<div style="background:{c};height:100%;width:{bar_pct}%;border-radius:3px;max-width:100%;"></div></div>'
                        f'<div style="width:140px;text-align:right;font-size:.75rem;color:{c};">{note}</div>'
                        f'</div>'
                    )
                mr_html = "".join(mr_parts)
                st.markdown(
                    f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:16px 18px;">'
                    + mr_html + '</div>',
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        # ── 5. Ativos Distintivos ────────────────────────────────────────────
        if assets:
            tip_assets = "Ativos Distintivos (Byron Sharp): elementos que a marca deve repetir consistentemente para ser reconhecida — cor, símbolo, jingle, slogan. Quanto mais únicos e constantes, mais eficiente é a comunicação."
            items_html = "".join(
                f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:8px;'
                f'padding:12px 16px;margin-bottom:8px;">'
                f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:5px;">'
                f'<span style="font-family:IBM Plex Mono,monospace;font-size:.6rem;color:#3DD6C0;'
                f'text-transform:uppercase;letter-spacing:.06em;">{_esc((a.get("category") or "").capitalize())}</span>'
                + (f'<span style="background:#F0A84018;color:#F0A840;border:1px solid #F0A84030;'
                   f'padding:1px 6px;border-radius:4px;font-size:.58rem;">{_esc(a.get("priority",""))}</span>'
                   if a.get("priority") else "")
                + f'</div><div style="font-size:.82rem;color:#A8B0C8;line-height:1.5;">{_esc(a.get("suggestion",""))}</div>'
                f'</div>'
                for a in assets[:5] if isinstance(a, dict)
            )
            st.markdown(
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#3DD6C0;'
                f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px;">'
                f'Ativos Distintivos Sugeridos{_tip(tip_assets, "#3DD6C0")}</div>'
                + items_html,
                unsafe_allow_html=True,
            )

    # ── Tab 5: Posicionamento ────────────────────────────────────────────────
    with tabs[4]:
        tip_pos = "Posicionamento de marca: o espaço único que a marca ocupa na mente do consumidor, diferenciando-a dos concorrentes. Define o que a marca promete e para quem."
        st.markdown(
            f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4A5270;'
            f'letter-spacing:.1em;text-transform:uppercase;margin-bottom:16px;">'
            f'Avaliação de Posicionamento{_tip(tip_pos, "#4F8CFF")}</div>',
            unsafe_allow_html=True,
        )
        pos = raw.get("positioning_assessment", "")
        if isinstance(pos, dict) and pos:
            rows_html = "".join(
                f'<div style="padding:10px 0;border-bottom:1px solid #161A24;">'
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.6rem;color:#4F8CFF;'
                f'text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px;">{_esc(k.replace("_"," ").capitalize())}</div>'
                f'<div style="font-size:.84rem;color:#A8B0C8;line-height:1.6;">{_esc(str(v))}</div>'
                f'</div>'
                for k, v in pos.items() if v
            )
            st.markdown(
                f'<div style="background:#10131C;border:1px solid #1E2235;border-radius:10px;padding:20px;">'
                + rows_html + '</div>',
                unsafe_allow_html=True,
            )
        elif isinstance(pos, str) and pos:
            st.markdown(_bp_text_card(pos), unsafe_allow_html=True)
        else:
            st.markdown('<div style="font-size:.82rem;color:#3D4260;">Posicionamento não calculado — execute com dados de briefing preenchidos.</div>', unsafe_allow_html=True)

    # ── Download ─────────────────────────────────────────────────────────────
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    _dl_btn(json.dumps(raw, ensure_ascii=False, indent=2),
            f"blueprint_{slug(name)}.json", "application/json",
            "↓  Exportar Blueprint (JSON)", "#4F8CFF")

# ═══════════════════════════════════════════════════════════════════════════════
# ROADMAP
# ═══════════════════════════════════════════════════════════════════════════════

def page_roadmap():
    _page_header("02", "Roadmap Agent", "#A37BFF",
                 "Plano operacional trimestral com squads especializados, OKRs e Grand Slam Offer.")

    _history_panel("roadmap", "#A37BFF")

    col_f, col_i = st.columns([3, 2], gap="large")
    with col_f:
        _field_label("Cliente")
        st.markdown('<div style="font-size:.75rem;color:#4A5270;margin:-10px 0 12px;line-height:1.5;">Selecione o cliente ativo na plataforma.</div>', unsafe_allow_html=True)
        ai_clients = load_adinsights_clients()
        bp_status  = None
        if ai_clients:
            sel    = st.selectbox("Cliente", range(len(ai_clients)),
                                  format_func=lambda i: ai_clients[i]["company_name"], key="rm_sel")
            client = ai_clients[sel]; cid = client["id"]; client_name = client["company_name"]
            if client.get("segment"):
                st.markdown(_badge(client["segment"], "#A37BFF"), unsafe_allow_html=True)
            if SUPABASE_OK:
                bp        = load_blueprint(cid)
                bp_status = bp
                txt = "Blueprint disponível" if bp else "Blueprint não encontrado"
                col = "#22C55E" if bp else "#EF4444"
                st.markdown(_badge(txt, col), unsafe_allow_html=True)
        elif not ADINSIGHTS_OK:
            _warn("Plataforma Ad Insights indisponível — verifique as configurações no .env")
            cid = st.text_input("Client ID (UUID)", key="rm_uuid")
            client_name = "—"; client = {}
        else:
            _warn("Nenhum cliente ativo encontrado.")
            cid = ""; client_name = "—"; client = {}

        _field_label("Periodo")
        auto_q  = f"Q{((datetime.now().month-1)//3)+1}-{datetime.now().year}"
        quarter = st.text_input("Quarter", value=auto_q, key="rm_q")

        _field_label("Squads a ativar")
        sq_all  = ["Copy Squad","Hormozi Squad","Brand Squad","Storytelling Squad","Traffic Masters","Movement Squad","MPV Copy System"]
        squads  = st.multiselect("Squads", sq_all, default=sq_all, key="rm_squads")

        st.markdown(
            f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:.62rem;color:#4A5270;'
            f'letter-spacing:.08em;text-transform:uppercase;margin:18px 0 0;">'
            f'Destino{_tip("Salvar: o roadmap fica registrado no histórico. Somente visualizar: exibe o resultado mas não armazena nada.", "#A37BFF")}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="font-size:.75rem;color:#4A5270;margin:4px 0 12px;line-height:1.5;">Escolha se o roadmap deve ser salvo ou apenas visualizado.</div>', unsafe_allow_html=True)
        mode        = st.radio("Destino rm", ["Salvar no histórico", "Somente visualizar"], key="rm_mode")
        export_only = mode == "Somente visualizar"

        has_blueprint = bool(bp_status)
        if not has_blueprint and ADINSIGHTS_OK and ai_clients:
            st.markdown(
                '<div style="background:#F0A84012;border:1px solid #F0A84030;border-radius:8px;'
                'padding:10px 14px;font-size:.8rem;color:#F0A840;margin-bottom:8px;">'
                '⚠ Blueprint não encontrado no banco de dados. Gere e <strong>salve</strong> o Blueprint '
                'deste cliente antes de criar o Roadmap (use "Salvar e compartilhar", não "Somente visualizar").'
                '</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        go = st.button(
            "Gerar Roadmap", type="primary", use_container_width=True,
            key="rm_run", disabled=not has_blueprint,
        )

    with col_i:
        _info_sidebar("Roadmap produz", [
            "Roadmap Estrategico", "Roadmap Operacional",
            "Copy Strategy (MPV)", "Social Strategy",
            "OKRs por squad", "Timeline semanal", "Grand Slam Offer",
        ], "#A37BFF")

    # Handle "Regerar" from history
    rm_regerar = st.session_state.pop("rm_regerar_entry", None)
    if rm_regerar and rm_regerar.get("client_id") and ai_clients:
        for idx, c in enumerate(ai_clients):
            if c["id"] == rm_regerar["client_id"]:
                st.session_state["rm_sel"] = idx
                break
        _info(f"Regerando roadmap de **{rm_regerar.get('client', '')}** — clique em Gerar Roadmap.")

    if go:
        if not cid: _err("Selecione um cliente."); return
        cmd = [sys.executable, str(ROOT / "roadmap_agent.py"), "--client-id", str(cid),
               "--client-name", client_name, "--quarter", quarter]
        if client.get("segment"): cmd += ["--client-segment", client["segment"]]
        if export_only: cmd.append("--dry-run")
        def on_ok(out, _cid=cid, _name=client_name, _q=quarter, _exp=export_only):
            rm_parsed = None
            for line in out.splitlines():
                if line.startswith("ROADMAP_JSON_RESULT:"):
                    try: rm_parsed = json.loads(line[len("ROADMAP_JSON_RESULT:"):])
                    except Exception: pass
                    break
            clean_log = "\n".join(l for l in out.splitlines() if not l.startswith("ROADMAP_JSON_RESULT:"))
            if _exp: _info("Roadmap exibido — nenhum dado armazenado.")
            with st.expander("Log de execução"): st.code(clean_log, language="text")
            result_file = ""
            if rm_parsed:
                fname = f"_result_roadmap_{slug(_name)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    (ROOT / fname).write_text(json.dumps(rm_parsed, ensure_ascii=False, indent=2), encoding="utf-8")
                    result_file = fname
                except Exception:
                    pass
            _append_history("roadmap", {
                "client": _name, "client_id": _cid,
                "notes": f"{_q} · {'somente visualizar' if _exp else 'salvo'}",
                "quarter": _q,
                "result_file": result_file,
            })
            if rm_parsed:
                st.success(f"Roadmap {_q} gerado — confidence {rm_parsed.get('confidence_score', 0):.0%}")
        _exec(cmd, ["Carregando blueprint...", "Ativando squads...", "Montando roadmap...", "Finalizando..."],
              600, f"Roadmap gerado — {client_name} · {quarter}", on_ok)

# ═══════════════════════════════════════════════════════════════════════════════
# COPY + SOCIAL
# ═══════════════════════════════════════════════════════════════════════════════

FRAMEWORKS = {
    "Auto — agente decide pelo nivel Schwartz": "auto",
    "PAS  ·  Gary Halbert  (Nivel 1-2)": "PAS",
    "Hook-Story-Offer  ·  David Ogilvy  (Nivel 3)": "Hook-Story-Offer",
    "SLAP+HSO  ·  Dan Kennedy  (Nivel 3-4)": "SLAP+HSO",
    "Harmon Story Circle  ·  Social Viral": "Harmon Story Circle",
    "BAB + Manifesto  ·  Institucional": "BAB+Manifesto",
    "Oferta Direta  ·  Eugene Schwartz  (Nivel 4-5)": "Direto",
}

PLATFORM_FORMATS = {
    "Meta":     ["Feed (1:1)", "Stories (9:16)", "Reels (9:16)", "Carrossel"],
    "LinkedIn": ["Post", "Carrossel", "Artigo Patrocinado"],
    "Google":   ["Display", "Search (texto)"],
    "TikTok":   ["In-Feed", "TopView"],
    "YouTube":  ["Pre-roll 15s", "Bumper 6s"],
}

PLATFORM_COLORS = {
    "meta":     "#1877F2",
    "linkedin": "#0A66C2",
    "google":   "#4285F4",
    "tiktok":   "#010101",
    "youtube":  "#FF0000",
}

def page_copy():
    _page_header("03", "Copy + Social Hub", "#3DD6C0",
                 "MPV Copy System — 5 camadas: Schwartz, Hormozi, Voz Cative, Narrativa, Byron Sharp.")

    def _load_hist_entry(entry):
        rpath = ROOT / entry.get("result_file", "")
        if not rpath.exists(): return
        with open(rpath, encoding="utf-8") as _f: d = json.load(_f)
        comp = entry.get("company", "")
        _sl  = entry.get("sl", slug(comp))
        pdf  = _build_pdf_html(d, comp, "", "", "")
        st.session_state["cp_results_data"]    = d
        st.session_state["cp_results_company"] = comp
        st.session_state["cp_results_sl"]      = _sl
        st.session_state["cp_results_pdf"]     = pdf
        st.rerun()

    _history_panel("copy", "#3DD6C0", on_load=_load_hist_entry)

    # ── Se há resultados em estado, mostrar deck e sair ───────────────────────
    if st.session_state.get("cp_results_data"):
        # Processar pedidos de regeração individual antes de renderizar
        _regen_data    = st.session_state["cp_results_data"]
        _regen_company = st.session_state.get("cp_results_company", "")
        _did_regen = False
        for _ri in range(20):
            if st.session_state.pop(f"regen_ad_{_ri}", False):
                _ads = _regen_data.get("ads", [])
                if _ri < len(_ads):
                    with st.spinner(f"Regerando Anúncio {_ri+1} via Claude..."):
                        _new = _regen_single_item("ad", _ads[_ri], _regen_company)
                    if _new:
                        _regen_data["ads"][_ri] = _new
                        st.session_state["cp_results_data"] = _regen_data
                _did_regen = True
                break
            if st.session_state.pop(f"regen_post_{_ri}", False):
                _posts = _regen_data.get("social_posts", [])
                if _ri < len(_posts):
                    with st.spinner(f"Regerando Post {_ri+1} via Claude..."):
                        _new = _regen_single_item("post", _posts[_ri], _regen_company)
                    if _new:
                        _regen_data["social_posts"][_ri] = _new
                        st.session_state["cp_results_data"] = _regen_data
                _did_regen = True
                break
        if _did_regen:
            st.rerun()

        if st.button("← Nova geração", key="cp_back_btn"):
            for k in ["cp_results_data", "cp_results_company", "cp_results_sl", "cp_results_pdf"]:
                st.session_state.pop(k, None)
            st.rerun()
        _show_copy(
            st.session_state["cp_results_data"],
            st.session_state.get("cp_results_company", ""),
            st.session_state.get("cp_results_sl", ""),
            st.session_state.get("cp_results_pdf", ""),
        )
        return

    # ── Mode select ────────────────────────────────────────────────────────────
    _field_label("Modo de operacao")
    cur_mode = st.session_state.get("cp_mode", "url")
    mc1, mc2 = st.columns(2, gap="medium")
    with mc1:
        active = cur_mode == "url"
        brd    = f"1px solid {'#0D9488' if active else '#1C1E2A'}"
        st.markdown(
            f'<div style="background:#0E0F16;border:{brd};border-radius:4px;padding:16px 18px;margin-bottom:8px;">'
            f'<div style="font-family:JetBrains Mono,monospace;font-size:.6rem;color:{"#3DD6C0" if active else "#2A2D3E"};letter-spacing:.1em;margin-bottom:6px;">MODO A</div>'
            f'<div style="font-size:.85rem;font-weight:600;color:#C8CDD8;margin-bottom:4px;">URL + Briefing</div>'
            f'<div style="font-size:.75rem;color:#555B6E;line-height:1.5;">Site, redes sociais e briefing. Sem Blueprint no banco.</div>'
            f'</div>', unsafe_allow_html=True)
        if st.button("Modo A", key="cp_mode_url", use_container_width=True):
            st.session_state["cp_mode"] = "url"; st.rerun()
    with mc2:
        active = cur_mode == "blueprint"
        brd    = f"1px solid {'#0D9488' if active else '#1C1E2A'}"
        st.markdown(
            f'<div style="background:#0E0F16;border:{brd};border-radius:4px;padding:16px 18px;margin-bottom:8px;">'
            f'<div style="font-family:JetBrains Mono,monospace;font-size:.6rem;color:{"#3DD6C0" if active else "#2A2D3E"};letter-spacing:.1em;margin-bottom:6px;">MODO B</div>'
            f'<div style="font-size:.85rem;font-weight:600;color:#C8CDD8;margin-bottom:4px;">Blueprint do Banco</div>'
            f'<div style="font-size:.75rem;color:#555B6E;line-height:1.5;">Usa o diagnóstico estratégico salvo na plataforma.</div>'
            f'</div>', unsafe_allow_html=True)
        if st.button("Modo B", key="cp_mode_bp", use_container_width=True):
            st.session_state["cp_mode"] = "blueprint"; st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    mode = st.session_state.get("cp_mode", "url")
    col_data, col_cfg = st.columns([3, 2], gap="large")

    with col_data:
        _field_label("Dados do cliente")
        if mode == "url":
            # ── Importar do Ad Insights ──
            ai_clients = load_adinsights_clients()
            if ai_clients:
                ai_opts  = ["— digitar manualmente —"] + [c["company_name"] for c in ai_clients]
                ai_sel_i = st.selectbox("Importar do Ad Insights (opcional)", range(len(ai_opts)),
                                        format_func=lambda i: ai_opts[i], key="cp_ai_sel")
                ai_sel_c = ai_clients[ai_sel_i - 1] if ai_sel_i > 0 else None
            else:
                ai_sel_c = None

            # Pre-fill session state from Ad Insights selection
            if ai_sel_c:
                _prev_sel = st.session_state.get("_cp_ai_prev_sel")
                if _prev_sel != ai_sel_c["id"]:
                    st.session_state["cp_company"] = ai_sel_c["company_name"]
                    st.session_state["cp_segment"] = ai_sel_c.get("segment", "")
                    st.session_state["cp_url"]     = ai_sel_c.get("website_url", "") or ""
                    st.session_state["cp_social"]  = (ai_sel_c.get("instagram_profile") or ai_sel_c.get("facebook_profile") or "")
                    st.session_state["_cp_ai_prev_sel"] = ai_sel_c["id"]
                    st.rerun()
            else:
                st.session_state.pop("_cp_ai_prev_sel", None)

            company  = st.text_input("Nome da empresa *", key="cp_company", placeholder="Ex: Empresa X")
            segment  = st.text_input("Segmento", key="cp_segment", placeholder="Ex: Agencia de Marketing")
            url_site = st.text_input("URL do site", key="cp_url", placeholder="https://")
            social   = st.text_input("Redes sociais", key="cp_social", placeholder="@empresa")
            briefing = st.text_area("Briefing *", key="cp_briefing", height=150,
                                    placeholder="Empresa, publico-alvo, diferenciais, metas...")
            cid = None; client_name = company
        else:
            clients = load_clients()
            if not clients: _warn("Sistema indisponível — use o Modo A."); return
            sel        = st.selectbox("Cliente", range(len(clients)),
                                      format_func=lambda i: clients[i]["name"], key="cp_bp_sel")
            client_obj = clients[sel]; cid = client_obj["id"]; client_name = client_obj["name"]; company = client_name
            if SUPABASE_OK:
                bp = load_blueprint(cid)
                txt = f"Blueprint disponível  ·  {bp.get('created_at','')[:10]}" if bp else "Blueprint não encontrado"
                col = "#22C55E" if bp else "#EF4444"
                st.markdown(_badge(txt, col), unsafe_allow_html=True)
                if not bp: _warn("Gere o Blueprint deste cliente primeiro.")
            briefing = st.text_area("Contexto adicional (opcional)", key="cp_briefing_bp", height=100,
                                    placeholder="Produto especifico, observacoes de campanha...")
            segment = url_site = social = ""

    with col_cfg:
        _field_label("Protocolo de copy")
        fw_label = st.selectbox("Protocolo", list(FRAMEWORKS.keys()), key="cp_fw")
        fw_value = FRAMEWORKS[fw_label]

        _field_label("Volume")
        num_ads    = st.slider("Anuncios pagos", 1, 6, 3, key="cp_n_ads")
        num_social = st.slider("Posts social media", 1, 6, 3, key="cp_n_soc")

        _field_label("Plataformas e formatos")
        plats = st.multiselect("Plataformas", list(PLATFORM_FORMATS.keys()),
                               default=["Meta", "LinkedIn"], key="cp_plats")
        # Formatos por plataforma selecionada
        selected_formats: dict[str, list] = {}
        for plat in plats:
            fmts = st.multiselect(f"  Formatos {plat}",
                                  PLATFORM_FORMATS[plat],
                                  default=PLATFORM_FORMATS[plat][:2],
                                  key=f"cp_fmt_{plat}")
            selected_formats[plat] = fmts

        _field_label("Extras")
        gen_lp  = st.checkbox("Landing Page completa", value=True, key="cp_lp")
        gen_vsl = st.checkbox("VSL (abertura + mecanismo)", value=True, key="cp_vsl")
        save_db = st.checkbox("Salvar no histórico", value=False, key="cp_save")

    if not ANTHROPIC_KEY:
        _err("ANTHROPIC_API_KEY nao configurada. Adicione ao .env"); return

    st.markdown("<hr>", unsafe_allow_html=True)

    # Verifica se ja existe resultado para exibir
    _prev_sl  = slug(company) if (mode == "url" and company.strip()) else None
    _prev_jp  = ROOT / f"_resultado_{_prev_sl}.json" if _prev_sl else None
    _has_prev = _prev_jp and _prev_jp.exists()

    btn_cols = st.columns([3, 1] if _has_prev else [1])
    with btn_cols[0]:
        go = st.button("Gerar Criativos MPV", type="primary", use_container_width=True, key="cp_run")
    if _has_prev:
        with btn_cols[1]:
            load_prev = st.button("Ver Ultimo Resultado", use_container_width=True, key="cp_load_prev")
        if load_prev:
            with open(_prev_jp, encoding="utf-8") as _f:
                _prev_data = json.load(_f)
            _prev_pdf = _build_pdf_html(_prev_data, company, segment or "", url_site or "", social or "")
            st.session_state["cp_results_data"]    = _prev_data
            st.session_state["cp_results_company"] = company
            st.session_state["cp_results_sl"]      = _prev_sl
            st.session_state["cp_results_pdf"]     = _prev_pdf
            st.rerun()

    if go:
        if mode == "url" and (not company.strip() or not briefing.strip()):
            _err("Nome da empresa e briefing sao obrigatorios."); return

        # Monta instrucao de formatos no briefing
        fmt_instructions = ""
        if selected_formats:
            lines = [f"  - {p}: {', '.join(fmts)}" for p, fmts in selected_formats.items() if fmts]
            if lines:
                fmt_instructions = "\n\n[FORMATOS SOLICITADOS (gere criativos especificos para cada formato):\n" + "\n".join(lines) + "]"

        full_briefing = briefing + fmt_instructions
        if fw_value != "auto":
            full_briefing = f"[PROTOCOLO OBRIGATORIO: use o framework {fw_value}]\n\n{full_briefing}"

        _sl = slug(company)
        out_path = ROOT / f"_resultado_{_sl}.json"

        cmd = [sys.executable, str(ROOT / "mpv_copy_system.py"),
               "--company", company,
               "--segment", segment or "Nao informado",
               "--url", url_site or "",
               "--social", social or "",
               "--briefing", full_briefing,
               "--num-ads", str(num_ads),
               "--num-social", str(num_social),
               "--output", str(out_path),
               "--no-browser"]
        if not save_db: cmd.append("--dry-run")

        def on_ok(out, _sl=_sl, _out_path=out_path, _company=company, _seg=segment, _url=url_site, _soc=social):
            if save_db: _info("Resultado salvo.")
            if not _out_path.exists():
                with st.expander("Output do agente"): st.code(out, language="text")
                _err("Arquivo de resultado nao encontrado. Verifique o log acima.")
                return
            with open(_out_path, encoding="utf-8") as f:
                data = json.load(f)
            pdf_html = _build_pdf_html(data, _company, _seg or "", _url or "", _soc or "")
            hp = ROOT / f"_relatorio_{_sl}.html"
            hp.write_text(pdf_html, encoding="utf-8")
            # salvar histórico
            ads   = data.get("ads", [])
            posts = data.get("social_posts", [])
            scores = [x.get("qc_score", 0) for x in ads + posts]
            avg_sc = round(sum(scores)/len(scores), 1) if scores else 0
            _append_history("copy", {
                "company": _company, "sl": _sl,
                "result_file": _out_path.name,
                "notes": f"{len(ads)} ads · {len(posts)} posts · score {avg_sc}",
            })
            st.session_state["cp_results_data"]    = data
            st.session_state["cp_results_company"] = _company
            st.session_state["cp_results_sl"]      = _sl
            st.session_state["cp_results_pdf"]     = pdf_html
            st.rerun()

        _exec(cmd,
              ["Construindo contexto...", "Claude MPV gerando criativos...",
               "Aplicando QC Kennedy...", "Finalizando..."],
              600, f"Criativos gerados — {company}", on_ok)


# ─── COPY DECK CARDS ─────────────────────────────────────────────────────────

def _regen_single_item(item_type: str, item: dict, company: str) -> dict | None:
    """Regenerate a single ad or post via Claude API."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
        is_ad = item_type == "ad"
        plat  = item.get("platform", "meta")
        fmt   = item.get("format", "Feed") if is_ad else ""

        if is_ad:
            current = json.dumps({
                "platform": plat, "format": fmt,
                "framework": item.get("framework", ""),
                "headline_image": item.get("headline_image", ""),
                "hook": item.get("hook", ""),
                "body": item.get("body", ""),
                "cta": item.get("cta", ""),
            }, ensure_ascii=False)
        else:
            current = json.dumps({
                "platform": plat,
                "type": item.get("type", ""),
                "narrative_template": item.get("narrative_template", ""),
                "hook_line_1": item.get("hook_line_1", ""),
                "body": item.get("body", ""),
                "cta": item.get("cta", ""),
                "hashtags": item.get("hashtags", ""),
            }, ensure_ascii=False)

        prompt = (
            f"Você é o MPV Copy System da Cative. Regere este {'anúncio' if is_ad else 'post'} "
            f"para '{company}'.\n\n"
            f"Versão atual (supere em criatividade, hook e impacto):\n{current}\n\n"
            "Mantenha os mesmos campos e plataforma. "
            "Retorne SOMENTE JSON válido, sem markdown."
        )
        resp = client.messages.create(
            model="claude-sonnet-4-6", max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        text = resp.content[0].text.strip()
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
        new_item = json.loads(text)
        new_item["platform"] = plat
        if is_ad:
            new_item["format"] = fmt
        return new_item
    except Exception:
        return None


def _set_regen_flag(item_type: str, idx: int):
    st.session_state[f"regen_{item_type}_{idx}"] = True


def _copy_label(text: str, color: str = "#3D4260"):
    st.markdown(
        f'<div style="font-family:JetBrains Mono,monospace;font-size:.58rem;color:{color};'
        f'letter-spacing:.1em;text-transform:uppercase;margin:10px 0 4px;">{text}</div>',
        unsafe_allow_html=True)


def _ad_mockup(ad: dict, idx: int):
    plat     = ad.get("platform", "meta").lower()
    fmt      = ad.get("format", "Feed")
    fw       = ad.get("framework", "")
    sc       = ad.get("qc_score", sum(1 for v in ad.get("qc_checklist", {}).values() if v))
    qc_col   = "#22C55E" if sc >= 7 else ("#F0A840" if sc >= 5 else "#F06060")
    pc       = PLATFORM_COLORS.get(plat, "#4F8CFF")
    headline = ad.get("headline_image", ad.get("headline", ""))
    hook     = ad.get("hook", "")
    body     = ad.get("body", "")
    cta      = ad.get("cta", "")
    hormozi  = (ad.get("hormozi_applied", "") or "")
    approach = (ad.get("approach", "") or "")

    # ── separator ──
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:12px;margin:18px 0 0;">'
        f'<span style="font-family:JetBrains Mono,monospace;font-size:.55rem;color:{pc};letter-spacing:.12em;">ANÚNCIO {idx+1:02d}</span>'
        f'<div style="flex:1;height:1px;background:linear-gradient({pc}44,transparent);"></div>'
        f'</div>',
        unsafe_allow_html=True)

    # ── card header ──
    tags_html = (
        f'<span style="background:{pc};color:#fff;border-radius:3px;padding:1px 7px;font-size:.55rem;font-weight:800;font-family:JetBrains Mono,monospace;letter-spacing:.08em;">{plat.upper()}</span>'
        + (f'<span style="background:#13141C;border:1px solid #1A1C28;color:#6B7280;border-radius:3px;padding:1px 6px;font-size:.55rem;font-family:JetBrains Mono,monospace;">{fmt}</span>' if fmt else '')
        + (f'<span style="background:#13141C;border:1px solid #1A1C28;color:#6B7280;border-radius:3px;padding:1px 6px;font-size:.55rem;font-family:JetBrains Mono,monospace;">{fw}</span>' if fw else '')
    )
    hdr_col, btn_col = st.columns([6, 1])
    with hdr_col:
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;'
            f'background:#07080D;border:1px solid #1A1C28;border-bottom:none;border-radius:6px 6px 0 0;padding:8px 12px;">'
            f'{tags_html}'
            f'<div style="margin-left:auto;background:{qc_col}18;border:1px solid {qc_col}33;border-radius:3px;'
            f'padding:2px 8px;font-size:.6rem;font-weight:700;color:{qc_col};font-family:JetBrains Mono,monospace;">QC {sc}/10</div>'
            f'</div>',
            unsafe_allow_html=True)
    with btn_col:
        st.button("↺ Regerar", key=f"regen_btn_ad_{idx}",
                  on_click=_set_regen_flag, args=("ad", idx),
                  use_container_width=True)

    # ── card body ──
    st.markdown('<div style="border:1px solid #1A1C28;border-radius:0 0 6px 6px;padding:16px 18px 18px;background:#0C0D13;margin-bottom:6px;">', unsafe_allow_html=True)

    if headline:
        _copy_label("Headline / Imagem", pc)
        st.markdown(f'<div style="font-size:1.15rem;font-weight:800;color:#E8EAF6;line-height:1.35;margin-bottom:4px;">{headline}</div>', unsafe_allow_html=True)

    hook_distinct = hook and hook.strip() != body.strip()
    if hook_distinct:
        _copy_label("Hook (primeiras linhas)")
        st.text_area("", value=hook, height=90, key=f"ad_hook_{idx}", label_visibility="collapsed")

    if body:
        _copy_label("Corpo do anúncio")
        st.text_area("", value=body, height=160, key=f"ad_body_{idx}", label_visibility="collapsed")

    if cta:
        _copy_label("CTA", pc)
        st.markdown(f'<div style="display:inline-block;background:{pc};color:#fff;border-radius:4px;padding:7px 22px;font-size:.82rem;font-weight:700;margin-top:4px;">{cta} &#8594;</div>', unsafe_allow_html=True)

    if hormozi or approach:
        _copy_label("Estratégia aplicada", "#2A2D3E")
        note = (" | ".join(filter(None, [approach, hormozi])))[:160]
        st.markdown(f'<div style="font-size:.65rem;color:#3D4260;font-family:JetBrains Mono,monospace;line-height:1.6;">{note}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def _post_mockup(post: dict, idx: int):
    plat      = post.get("platform", "instagram").lower()
    tmpl      = post.get("narrative_template", "")
    sc        = post.get("qc_score", sum(1 for v in post.get("qc_checklist", {}).values() if v))
    qc_col    = "#3DD6C0" if sc >= 9 else ("#22C55E" if sc >= 7 else ("#F0A840" if sc >= 5 else "#F06060"))
    pc        = PLATFORM_COLORS.get(plat, "#0A66C2")
    hook      = post.get("hook_line_1", "")
    body      = post.get("body", "")
    cta       = post.get("cta", "")
    tags      = post.get("hashtags", "")
    post_type = post.get("type", "").replace("_", " ").title()

    # ── separator ──
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:12px;margin:18px 0 0;">'
        f'<span style="font-family:JetBrains Mono,monospace;font-size:.55rem;color:{pc};letter-spacing:.12em;">POST {idx+1:02d}</span>'
        f'<div style="flex:1;height:1px;background:linear-gradient({pc}44,transparent);"></div>'
        f'</div>',
        unsafe_allow_html=True)

    tags_html = (
        f'<span style="background:{pc};color:#fff;border-radius:3px;padding:1px 7px;font-size:.55rem;font-weight:800;font-family:JetBrains Mono,monospace;letter-spacing:.08em;">{plat.upper()}</span>'
        + (f'<span style="background:#13141C;border:1px solid #1A1C28;color:#6B7280;border-radius:3px;padding:1px 6px;font-size:.55rem;font-family:JetBrains Mono,monospace;">{post_type}</span>' if post_type else '')
        + (f'<span style="background:#13141C;border:1px solid #1A1C28;color:#6B7280;border-radius:3px;padding:1px 6px;font-size:.55rem;font-family:JetBrains Mono,monospace;">{tmpl}</span>' if tmpl else '')
    )
    hdr_col, btn_col = st.columns([6, 1])
    with hdr_col:
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;'
            f'background:#07080D;border:1px solid #1A1C28;border-bottom:none;border-radius:6px 6px 0 0;padding:8px 12px;">'
            f'{tags_html}'
            f'<div style="margin-left:auto;background:{qc_col}18;border:1px solid {qc_col}33;border-radius:3px;'
            f'padding:2px 8px;font-size:.6rem;font-weight:700;color:{qc_col};font-family:JetBrains Mono,monospace;">QC {sc}/10</div>'
            f'</div>',
            unsafe_allow_html=True)
    with btn_col:
        st.button("↺ Regerar", key=f"regen_btn_post_{idx}",
                  on_click=_set_regen_flag, args=("post", idx),
                  use_container_width=True)

    st.markdown('<div style="border:1px solid #1A1C28;border-radius:0 0 6px 6px;padding:16px 18px 18px;background:#0C0D13;margin-bottom:6px;">', unsafe_allow_html=True)

    hook_distinct = hook and hook.strip() not in body.strip()[:200]
    if hook_distinct:
        _copy_label("Hook (linha de abertura)", pc)
        st.markdown(f'<div style="font-size:1.05rem;font-weight:800;color:#E8EAF6;line-height:1.4;margin-bottom:4px;">{hook}</div>', unsafe_allow_html=True)

    if body:
        _copy_label("Corpo do post")
        st.text_area("", value=body, height=180, key=f"post_body_{idx}", label_visibility="collapsed")

    if cta:
        _copy_label("CTA", pc)
        st.markdown(f'<div style="font-size:.82rem;font-weight:700;color:{pc};margin-top:4px;">{cta}</div>', unsafe_allow_html=True)

    if tags:
        _copy_label("Hashtags", "#2A2D3E")
        st.markdown(f'<div style="font-size:.68rem;color:#3D4260;line-height:1.8;font-family:JetBrains Mono,monospace;">{tags}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def _show_copy(data: dict, company: str, sl: str, pdf_html: str):
    ads   = data.get("ads", [])
    posts = data.get("social_posts", [])
    all_c = ads + posts
    scores = [x.get("qc_score", sum(1 for v in x.get("qc_checklist", {}).values() if v)) for x in all_c]
    passed = sum(1 for s in scores if s >= 7)
    avg    = round(sum(scores) / len(scores), 1) if scores else 0
    ac = "#3DD6C0"

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── banner resultado ──
    st.markdown(f"""
    <div style="background:linear-gradient(90deg,{ac}18,#0C0D13);border:1px solid {ac}40;border-left:3px solid {ac};
                border-radius:6px;padding:14px 18px;margin-bottom:12px;display:flex;align-items:center;gap:24px;flex-wrap:wrap;">
      <div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:.56rem;color:{ac};letter-spacing:.12em;margin-bottom:3px;">CRIATIVOS GERADOS · MPV COPY SYSTEM</div>
        <div style="font-family:'Bebas Neue',sans-serif;font-size:1.3rem;color:#E2E6F3;letter-spacing:.5px;">{company.upper()}</div>
      </div>
      <div style="display:flex;gap:20px;flex-wrap:wrap;">
        <div style="text-align:center;"><div style="font-family:'Bebas Neue',sans-serif;font-size:1.6rem;color:#E2E6F3;">{len(ads)}</div><div style="font-size:.56rem;color:#555B6E;font-family:'JetBrains Mono',monospace;">ANÚNCIOS</div></div>
        <div style="text-align:center;"><div style="font-family:'Bebas Neue',sans-serif;font-size:1.6rem;color:#E2E6F3;">{len(posts)}</div><div style="font-size:.56rem;color:#555B6E;font-family:'JetBrains Mono',monospace;">POSTS</div></div>
        <div style="text-align:center;"><div style="font-family:'Bebas Neue',sans-serif;font-size:1.6rem;color:{'#22C55E' if passed==len(all_c) else '#F0A840'};">{passed}/{len(all_c)}</div><div style="font-size:.56rem;color:#555B6E;font-family:'JetBrains Mono',monospace;">QC APROVADO</div></div>
        <div style="text-align:center;"><div style="font-family:'Bebas Neue',sans-serif;font-size:1.6rem;color:#E2E6F3;">{avg}</div><div style="font-size:.56rem;color:#555B6E;font-family:'JetBrains Mono',monospace;">SCORE MÉDIO</div></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── DOWNLOAD PRINCIPAL ── grande, proeminente ──
    b64_html = base64.b64encode(pdf_html.encode("utf-8")).decode()
    b64_json = base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2, default=str).encode("utf-8")).decode()
    st.markdown(
        f'<div style="display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap;">'
        f'<a href="data:text/html;base64,{b64_html}" download="relatorio_{sl}.html" style="text-decoration:none;flex:1;min-width:220px;">'
        f'<div style="background:#E8611A;color:#fff;border-radius:5px;padding:13px 22px;font-size:.88rem;'
        f'font-weight:700;text-align:center;cursor:pointer;font-family:DM Sans,sans-serif;letter-spacing:.03em;'
        f'text-transform:uppercase;box-shadow:0 0 18px #E8611A33;">'
        f'&#11123; Baixar Plano Completo (HTML/PDF)</div></a>'
        f'<a href="data:application/json;base64,{b64_json}" download="criativos_{sl}.json" style="text-decoration:none;">'
        f'<div style="background:#1A1C28;border:1px solid #2563EB44;color:#7EB3FF;border-radius:5px;padding:13px 18px;'
        f'font-size:.78rem;font-weight:600;text-align:center;cursor:pointer;font-family:DM Sans,sans-serif;'
        f'letter-spacing:.03em;text-transform:uppercase;">JSON</div></a>'
        f'</div>'
        f'<div style="font-size:.6rem;color:#2A2D3E;margin-bottom:16px;font-family:JetBrains Mono,monospace;">'
        f'Abra o HTML no navegador · Ctrl+P → Salvar como PDF · os campos de texto acima são editáveis e copiáveis'
        f'</div>',
        unsafe_allow_html=True)

    # ── tabs ──
    tab_labels = ["Anúncios Pagos", "Social Media", "Landing Page", "VSL"]
    tabs = st.tabs(tab_labels)

    with tabs[0]:
        if not ads:
            _info("Nenhum anúncio gerado.")
        else:
            for i, ad in enumerate(ads):
                _ad_mockup(ad, i)
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    with tabs[1]:
        if not posts:
            _info("Nenhum post gerado.")
        else:
            for i, post in enumerate(posts):
                _post_mockup(post, i)
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    with tabs[2]:
        lp_h = data.get("lp_headline", "")
        if lp_h:
            _copy_label("Headline principal", "#22C55E")
            st.markdown(f'<div style="font-size:1.4rem;font-weight:800;color:#E2E6F3;line-height:1.3;margin-bottom:6px;">{lp_h}</div>', unsafe_allow_html=True)
            sub = data.get("lp_subheadline", "")
            if sub:
                _copy_label("Subheadline")
                st.markdown(f'<div style="font-size:.95rem;color:#7B8099;font-style:italic;margin-bottom:10px;">{sub}</div>', unsafe_allow_html=True)
            for sec in data.get("lp_sections", []):
                lbl = sec.get("type", "secao").upper().replace("_", " ")
                with st.expander(lbl, expanded=False):
                    st.text_area("", value=sec.get("content", ""), height=100,
                                 key=f"lp_{lbl}", label_visibility="collapsed")
        else:
            _info("LP nao gerada.")

    with tabs[3]:
        vsl_h = data.get("vsl_hook", "")
        if vsl_h:
            _copy_label("Hook de abertura", "#3DD6C0")
            st.markdown(f'<div style="font-size:1rem;color:#E2E6F3;font-style:italic;line-height:1.55;margin-bottom:10px;">{vsl_h}</div>', unsafe_allow_html=True)
            mec = data.get("vsl_mechanism", "")
            if mec:
                _copy_label("Mecanismo central")
                st.text_area("", value=mec, height=120, key="vsl_mec", label_visibility="collapsed")
        else:
            _info("VSL nao gerado.")


# ─── PDF HTML GENERATOR ───────────────────────────────────────────────────────

def _build_pdf_html(data: dict, company: str, segment: str, url: str, social: str) -> str:
    ads   = data.get("ads", [])
    posts = data.get("social_posts", [])
    all_c = ads + posts
    scores = [sum(1 for v in x.get("qc_checklist", {}).values() if v) for x in all_c]
    passed = sum(1 for s in scores if s >= 7)
    avg    = round(sum(scores) / len(scores), 1) if scores else 0
    date_str = datetime.now().strftime("%d/%m/%Y")

    def tag(text, color="#E8611A"):
        return f'<span style="background:{color}18;color:{color};border:1px solid {color}33;padding:2px 8px;border-radius:3px;font-size:.6rem;font-weight:700;font-family:JetBrains Mono,monospace;letter-spacing:.05em;">{text}</span>'

    def ad_block(ad, i):
        plat = ad.get("platform","meta").lower()
        pc   = PLATFORM_COLORS.get(plat, "#4F8CFF")
        sc   = sum(1 for v in ad.get("qc_checklist",{}).values() if v)
        qcc  = "#22C55E" if sc >= 7 else "#EF4444"
        return f"""
        <div style="border:1px solid #1C1E2A;border-radius:6px;margin-bottom:20px;overflow:hidden;page-break-inside:avoid;">
          <div style="background:#07080D;padding:8px 14px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1C1E2A;">
            <div style="display:flex;gap:6px;align-items:center;">
              <span style="background:{pc};color:#fff;font-family:JetBrains Mono;font-size:.58rem;font-weight:700;padding:2px 8px;border-radius:2px;">{plat.upper()}</span>
              <span style="font-family:JetBrains Mono;font-size:.6rem;color:#555B6E;">{ad.get("format","").upper()} · {ad.get("framework","")}</span>
            </div>
            <span style="background:{qcc}18;color:{qcc};border:1px solid {qcc}33;font-family:JetBrains Mono;font-size:.6rem;padding:2px 8px;border-radius:2px;">QC {sc}/10 · AD {i+1}</span>
          </div>
          <div style="background:#13141C;padding:20px;text-align:center;border-bottom:1px solid #1C1E2A;">
            <div style="font-size:1rem;font-weight:700;color:#E2E6F3;font-style:italic;line-height:1.4;">{ad.get("headline_image","")}</div>
          </div>
          <div style="padding:14px 16px;">
            <div style="border-left:2px solid {pc};padding-left:10px;margin-bottom:10px;">
              <div style="font-size:.72rem;font-weight:600;color:#8B8FA8;line-height:1.6;">{ad.get("hook","")}</div>
            </div>
            <div style="font-size:.72rem;color:#555B6E;line-height:1.65;margin-bottom:12px;white-space:pre-wrap;">{ad.get("body","")}</div>
            <div style="display:inline-block;background:{pc};color:#fff;border-radius:3px;padding:6px 16px;font-size:.72rem;font-weight:600;">{ad.get("cta","")}</div>
          </div>
        </div>"""

    def post_block(p, i):
        plat = p.get("platform","instagram").lower()
        pc   = PLATFORM_COLORS.get(plat, "#0A66C2")
        sc   = sum(1 for v in p.get("qc_checklist",{}).values() if v)
        qcc  = "#3DD6C0" if sc >= 9 else ("#22C55E" if sc >= 7 else "#EF4444")
        return f"""
        <div style="border:1px solid #1C1E2A;border-radius:6px;margin-bottom:20px;overflow:hidden;page-break-inside:avoid;">
          <div style="background:#07080D;padding:8px 14px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1C1E2A;">
            <div style="display:flex;gap:6px;align-items:center;">
              <span style="background:{pc};color:#fff;font-family:JetBrains Mono;font-size:.58rem;font-weight:700;padding:2px 8px;border-radius:2px;">{plat.upper()}</span>
              <span style="font-family:JetBrains Mono;font-size:.6rem;color:#555B6E;">{p.get("narrative_template","")}</span>
            </div>
            <span style="background:{qcc}18;color:{qcc};border:1px solid {qcc}33;font-family:JetBrains Mono;font-size:.6rem;padding:2px 8px;border-radius:2px;">QC {sc}/10 · POST {i+1}</span>
          </div>
          <div style="padding:14px 16px;">
            <div style="font-size:.9rem;font-weight:700;color:#E2E6F3;margin-bottom:8px;line-height:1.4;">{p.get("hook_line_1","")}</div>
            <div style="font-size:.75rem;color:#8B8FA8;line-height:1.7;white-space:pre-wrap;margin-bottom:10px;">{p.get("body","")}</div>
            <div style="font-size:.72rem;font-weight:600;color:{pc};margin-bottom:5px;">{p.get("cta","")}</div>
            <div style="font-size:.65rem;color:#3D4260;">{p.get("hashtags","")}</div>
          </div>
        </div>"""

    ads_html   = "".join(ad_block(a, i) for i, a in enumerate(ads))
    posts_html = "".join(post_block(p, i) for i, p in enumerate(posts))

    lp_html = ""
    if data.get("lp_headline"):
        secs = "".join(f'<div style="margin-bottom:16px;"><div style="font-family:JetBrains Mono;font-size:.6rem;color:#555B6E;letter-spacing:.1em;margin-bottom:4px;">{s.get("type","").upper().replace("_"," ")}</div><div style="font-size:.8rem;color:#8B8FA8;white-space:pre-wrap;line-height:1.65;">{s.get("content","")}</div></div>' for s in data.get("lp_sections",[]))
        lp_html = f'<div style="page-break-before:always;"><h2 style="font-family:Bebas Neue;font-size:1.6rem;color:#22C55E;letter-spacing:.5px;margin-bottom:16px;">Landing Page</h2><div style="background:#13141C;border:1px solid #1C1E2A;border-radius:6px;padding:24px;margin-bottom:16px;"><div style="font-size:1.3rem;font-weight:700;color:#E2E6F3;margin-bottom:8px;">{data["lp_headline"]}</div><div style="font-size:.85rem;color:#555B6E;font-style:italic;">{data.get("lp_subheadline","")}</div></div>{secs}</div>'

    vsl_html = ""
    if data.get("vsl_hook"):
        vsl_html = f'<div style="page-break-before:always;"><h2 style="font-family:Bebas Neue;font-size:1.6rem;color:#0D9488;letter-spacing:.5px;margin-bottom:16px;">VSL</h2><div style="background:#13141C;border:1px solid #1C1E2A;border-top:2px solid #0D9488;border-radius:6px;padding:20px;margin-bottom:14px;"><div style="font-family:JetBrains Mono;font-size:.6rem;color:#0D9488;letter-spacing:.1em;margin-bottom:8px;">HOOK DE ABERTURA</div><div style="font-size:.95rem;color:#E2E6F3;font-style:italic;line-height:1.5;">{data["vsl_hook"]}</div></div><div style="font-size:.78rem;color:#8B8FA8;white-space:pre-wrap;line-height:1.65;">{data.get("vsl_mechanism","")}</div></div>'

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Criativos MPV — {company}</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'DM Sans',sans-serif;background:#0A0B10;color:#C8CDD8;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.wrap{{max-width:860px;margin:0 auto;padding:40px 32px}}
@media print{{body{{background:#0A0B10}}.wrap{{padding:20px}}}}
</style>
</head>
<body>
<div class="wrap">
  <!-- COVER -->
  <div style="border-bottom:1px solid #1C1E2A;padding-bottom:28px;margin-bottom:32px;">
    <div style="font-family:JetBrains Mono;font-size:.6rem;color:#E8611A;letter-spacing:.15em;margin-bottom:12px;">CATIVE INTELLIGENCE HUB · MPV COPY SYSTEM</div>
    <div style="font-family:'Bebas Neue';font-size:2.4rem;color:#E2E6F3;letter-spacing:1px;margin-bottom:6px;">{company}</div>
    <div style="font-size:.85rem;color:#555B6E;margin-bottom:18px;">{segment}{"  ·  " + url if url else ""}{"  ·  " + social if social else ""}</div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;">
      {tag(f"{len(ads)} Anuncios")}
      {tag(f"{len(posts)} Posts", "#0A66C2")}
      {tag(f"QC {passed}/{len(all_c)} aprovados", "#22C55E")}
      {tag(f"Score medio {avg}/10", "#A37BFF")}
      {tag(date_str, "#555B6E")}
    </div>
  </div>
  <!-- ADS -->
  {"" if not ads else f'<h2 style="font-family:Bebas Neue;font-size:1.6rem;color:#E8611A;letter-spacing:.5px;margin-bottom:18px;">Anuncios Pagos</h2>' + ads_html}
  <!-- POSTS -->
  {"" if not posts else f'<div style="page-break-before:always;"><h2 style="font-family:Bebas Neue;font-size:1.6rem;color:#0A66C2;letter-spacing:.5px;margin-bottom:18px;">Social Media</h2>' + posts_html + "</div>"}
  {lp_html}
  {vsl_html}
</div>
</body>
</html>"""

# ═══════════════════════════════════════════════════════════════════════════════
# SHARED UI HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

_PAGE_ICON = {
    "01": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>',
    "02": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>',
    "03": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>',
}

def _page_header(num: str, title: str, color: str, desc: str):
    icon_svg = _PAGE_ICON.get(num, "")
    st.markdown(f"""
    <div style="background:linear-gradient(180deg,{color}10 0%,transparent 100%);
                border-bottom:1px solid {color}20;margin:-0px -2.8rem 28px;
                padding:28px 2.8rem 24px;">
      <div style="display:flex;align-items:center;gap:14px;margin-bottom:8px;">
        <div style="width:40px;height:40px;background:{color}20;border:1px solid {color}30;
                    border-radius:10px;display:flex;align-items:center;justify-content:center;
                    flex-shrink:0;color:{color};">
          {icon_svg}
        </div>
        <div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:.58rem;color:{color};
                      letter-spacing:.15em;text-transform:uppercase;margin-bottom:2px;">Agente {num}</div>
          <h1 style="font-family:'Instrument Sans',sans-serif;font-size:1.5rem;font-weight:700;
                     color:#E2E8F8;letter-spacing:-.01em;line-height:1.1;margin:0;">{title}</h1>
        </div>
      </div>
      <p style="font-size:.82rem;color:#4A5270;max-width:580px;line-height:1.65;margin:0 0 0 54px;">{desc}</p>
    </div>
    """, unsafe_allow_html=True)


def _info_sidebar(title: str, items: list, color: str, mono: bool = False):
    muted = color in ("#1C1E2A", "#161A24")
    item_color = "#2A3050" if muted else "#6070A0"
    dot_color  = "#2A3050" if muted else color
    items_html = "".join(
        f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:7px;">'
        f'<div style="width:4px;height:4px;background:{dot_color};border-radius:50%;flex-shrink:0;"></div>'
        f'<span style="font-size:.{"72" if mono else "78"}rem;color:{item_color};'
        f'font-family:{"IBM Plex Mono,monospace" if mono else "DM Sans,sans-serif"};">{x}</span>'
        f'</div>'
        for x in items
    )
    st.markdown(
        f'<div style="background:#0B0D13;border:1px solid #161A24;border-radius:10px;padding:16px 18px;">'
        f'<div style="font-family:IBM Plex Mono,monospace;font-size:.58rem;color:{"#2A3050" if muted else color};'
        f'letter-spacing:.12em;text-transform:uppercase;margin-bottom:12px;">{title}</div>'
        f'{items_html}</div>',
        unsafe_allow_html=True,
    )

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    if "page"    not in st.session_state: st.session_state["page"]    = "home"
    if "cp_mode" not in st.session_state: st.session_state["cp_mode"] = "url"

    page = st.session_state.get("page", "home")
    inject_css(page)
    sidebar()

    if   page == "home":      page_home()
    elif page == "blueprint": page_blueprint()
    elif page == "roadmap":   page_roadmap()
    elif page == "copy":      page_copy()


if __name__ == "__main__":
    main()
