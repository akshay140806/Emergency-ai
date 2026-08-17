
import streamlit as st
import requests
import time
from datetime import datetime

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Emergency Intelligence Fusion System",
    page_icon="🚨", layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
  .stApp { background-color: #0d1117; color: #e6edf3; }
  .header-container {
    background: linear-gradient(135deg, #161b22, #1c2128);
    border: 1px solid #30363d; border-radius: 12px;
    padding: 24px 32px; margin-bottom: 24px; text-align: center;
  }
  .header-title { font-size: 2.1rem; font-weight: 800; color: #f0f6fc; }
  .header-subtitle { font-size: 0.95rem; color: #8b949e; margin-top: 6px; }
  .live-badge {
    display: inline-block; background: #da3633; color: white;
    font-size: 0.7rem; font-weight: 700; padding: 3px 10px;
    border-radius: 20px; letter-spacing: 1px; margin-left: 12px;
    vertical-align: middle; animation: pulse 1.5s infinite;
  }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }
  .metric-card {
    background: #161b22; border: 1px solid #30363d;
    border-radius: 10px; padding: 20px 24px; text-align: center;
  }
  .metric-value { font-size: 2.4rem; font-weight: 800; margin: 0; }
  .metric-label { font-size: 0.85rem; color: #8b949e; margin-top: 4px; }
  .card-high   { background:#1a0a0a; border:1.5px solid #da3633; border-left:5px solid #da3633; border-radius:10px; padding:18px 20px; margin-bottom:14px; }
  .card-medium { background:#1a1200; border:1.5px solid #d29922; border-left:5px solid #d29922; border-radius:10px; padding:18px 20px; margin-bottom:14px; }
  .card-low    { background:#0a1a0a; border:1.5px solid #3fb950; border-left:5px solid #3fb950; border-radius:10px; padding:18px 20px; margin-bottom:14px; }
  .badge-high   { background:#da3633; color:#fff; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:700; }
  .badge-medium { background:#d29922; color:#fff; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:700; }
  .badge-low    { background:#3fb950; color:#fff; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:700; }
  .badge-cat    { background:#21262d; color:#8b949e; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; border:1px solid #30363d; }
  .source-chip  { display:inline-block; background:#21262d; border:1px solid #30363d; color:#c9d1d9; padding:2px 9px; border-radius:20px; font-size:0.78rem; margin-right:5px; }
  .report-badge { background:#388bfd22; border:1px solid #388bfd; color:#79c0ff; padding:2px 10px; border-radius:20px; font-size:0.8rem; font-weight:700; }
  .section-header { font-size:0.8rem; font-weight:700; color:#8b949e; letter-spacing:1px; text-transform:uppercase; margin-bottom:12px; border-bottom:1px solid #21262d; padding-bottom:6px; }
  #MainMenu{visibility:hidden} footer{visibility:hidden} .stDeployButton{display:none}
</style>
""", unsafe_allow_html=True)

SOURCE_ICONS = {"Call":"📞 Call","App":"📱 App","Text":"💬 Text","Image":"🖼 Image"}
CATEGORY_ICONS = {"Police":"🚔","Medical":"🏥","Fire":"🔥","Accident":"🚗"}
SEVERITY_ORDER = {"High":0,"Medium":1,"Low":2}

# ── FETCH DATA ──
def fetch_incidents():
    try:
        r = requests.get(f"{API}/incidents", timeout=3)
        return r.json() if r.ok else []
    except Exception:
        return []

def fetch_summary():
    try:
        r = requests.get(f"{API}/summary", timeout=3)
        return r.json() if r.ok else {}
    except Exception:
        return {}

# ── SESSION STATE ──
if "last_update" not in st.session_state:
    st.session_state.last_update = datetime.now()
if "update_count" not in st.session_state:
    st.session_state.update_count = 0

REFRESH = 5
now = datetime.now()
if (now - st.session_state.last_update).total_seconds() >= REFRESH:
    st.session_state.last_update = now
    st.session_state.update_count += 1

incidents = sorted(
    fetch_incidents(),
    key=lambda x: (SEVERITY_ORDER.get(x.get("severity","Low"), 2), -x.get("report_count", 0))
)
summary = fetch_summary()

# ── HEADER ──
st.markdown(f"""
<div class="header-container">
  <div class="header-title">🚨 Emergency Intelligence Fusion System <span class="live-badge">● LIVE</span></div>
  <div class="header-subtitle">Real-Time Incident Monitoring Dashboard &nbsp;|&nbsp; Last sync: {st.session_state.last_update.strftime("%H:%M:%S")} &nbsp;|&nbsp; Updates: {st.session_state.update_count}</div>
</div>""", unsafe_allow_html=True)

# ── METRICS ──
c1,c2,c3,c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#f0f6fc">{summary.get("total_incidents",len(incidents))}</div><div class="metric-label">Total Incidents</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#da3633">{summary.get("high_severity",0)}</div><div class="metric-label">High Severity</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#388bfd">{summary.get("total_reports",0)}</div><div class="metric-label">Total Reports</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#d29922">{summary.get("total_affected",0)}</div><div class="metric-label">Total Affected</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── INCIDENT CARDS ──
if not incidents:
    st.warning("⚠️ No incidents found. Make sure the backend is running: `cd backend && uvicorn main:app --reload`")
else:
    st.markdown('<div class="section-header">📋 Active Incidents — Priority Order</div>', unsafe_allow_html=True)
    for inc in incidents:
        sev      = inc.get("severity","Low")
        cat      = inc.get("category","")
        cat_icon = CATEGORY_ICONS.get(cat,"")
        sources  = inc.get("sources",[])
        chips    = "".join(f'<span class="source-chip">{SOURCE_ICONS.get(s,s)}</span>' for s in sources)
        ts       = inc.get("timestamp","")[:16].replace("T"," ")

        st.markdown(f"""
        <div class="card-{sev.lower()}">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
            <div>
              <span style="color:#8b949e;font-size:0.78rem">ID #{inc['id']}</span> &nbsp;
              <span class="badge-cat">{cat_icon} {cat}</span> &nbsp;
              <span class="badge-{sev.lower()}">{sev.upper()}</span>
            </div>
            <span style="color:#8b949e;font-size:0.78rem">🕐 {ts}</span>
          </div>
          <div style="font-size:1.05rem;font-weight:700;color:#f0f6fc;margin-top:10px">📍 {inc.get('location','')}</div>
          <div style="margin-top:10px;display:flex;gap:20px;flex-wrap:wrap;align-items:center">
            <span class="report-badge">📊 {inc.get('report_count',0)} Reports</span>
            <span style="color:#8b949e;font-size:0.85rem">👥 {inc.get('affected_count',0)} Affected</span>
            <span>{chips}</span>
          </div>
        </div>""", unsafe_allow_html=True)

        with st.expander(f"🔍 Details — Incident #{inc['id']} | {inc.get('location','')}"):
            d1,d2 = st.columns(2)
            with d1:
                st.markdown("**Incident Overview**")
                for k,v in [("ID",f"`{inc['id']}`"),("Location",inc.get('location','')),
                             ("Category",f"{cat_icon} {cat}"),("Severity",sev),
                             ("Reports",inc.get('report_count',0)),("Affected",inc.get('affected_count',0)),
                             ("Status",inc.get('status','')),("Timestamp",ts)]:
                    st.markdown(f"- **{k}:** {v}")
            with d2:
                st.markdown("**Sources**")
                for s in sources:
                    st.markdown(f"- {SOURCE_ICONS.get(s,s)}")
                if inc.get("latitude"):
                    st.markdown(f"**Location Coords**\n- Lat: `{inc['latitude']}`\n- Lon: `{inc['longitude']}`")

# ── REFRESH ──
st.markdown("---")
rc1,rc2 = st.columns([3,1])
with rc1:
    elapsed = (datetime.now()-st.session_state.last_update).total_seconds()
    st.markdown(f'<span style="color:#8b949e;font-size:0.78rem">Auto-refreshing every {REFRESH}s. Next in ~{max(0,REFRESH-int(elapsed))}s</span>', unsafe_allow_html=True)
with rc2:
    if st.button("🔄 Refresh Now"):
        st.session_state.last_update = datetime.now()
        st.rerun()

time.sleep(REFRESH)
st.rerun()
