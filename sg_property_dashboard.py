import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SG Property Dashboard",
    page_icon="🏙️",
    layout="wide"
)

# ─── CUSTOM CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #060c18; }
    .stApp { background-color: #060c18; color: #f1f5f9; }
    h1, h2, h3 { color: #f1f5f9; }
    .metric-card {
        background: #0d1a2d;
        border: 1px solid #1e2d45;
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-label { font-size: 11px; color: #475569; text-transform: uppercase; letter-spacing: 1px; }
    .metric-value { font-size: 28px; font-weight: 700; font-family: monospace; }
    .note-box {
        background: #0a1423;
        border: 1px solid #1e2d45;
        border-left: 3px solid #fbbf24;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 12px;
        color: #64748b;
        margin-top: 16px;
    }
    div[data-testid="stTabs"] button { color: #64748b; }
    div[data-testid="stTabs"] button[aria-selected="true"] { color: #60a5fa; border-bottom-color: #3b82f6; }
</style>
""", unsafe_allow_html=True)

# ─── DATA ────────────────────────────────────────────────────────────────────
# URA PPI annual % change
# [R] = reconstructed from contemporaneous analyst commentary (1998-2014)
# Published consensus = CBRE, Knight Frank, DBS, PropNex, OrangeTee, ERA (2015-2025)

data = [
    # year, actual, regime, event, fcst_low, fcst_mid, fcst_high, consensus, reconstructed
    (1998, -44.7, "Crisis",   "Asian Financial Crisis — worst single-year crash",      -15.0, -12.0,  -8.0, "DTZ/JLL: orderly -8 to -15% correction. Actual collapse -45% shocked market.",         True),
    (1999,  -1.9, "Recovery", "Post-AFC trough; slow stabilisation",                    -8.0,  -3.0,   0.0, "Analysts expected continued weakness -3 to -8%; actual -1.9% beat consensus.",           True),
    (2000,  -2.0, "Recovery", "Dot-com bust reversed early recovery optimism",           0.0,   2.5,   5.0, "Early 2000 consensus: recovery +2 to +5%. Dot-com bust in H2 not priced in.",            True),
    (2001, -10.0, "Crisis",   "9/11 shock + dot-com recession",                         -6.0,  -3.0,   0.0, "Pre-year: flat to -3%. Post-9/11 revised to -5 to -10%. Actual hit revised floor.",      True),
    (2002,  -3.4, "Bear",     "Continued post-dot-com/9/11 weakness",                   -5.0,  -3.0,  -1.0, "Consensus: continued decline -2 to -5%. Actual -3.4% in line.",                          True),
    (2003,  -3.2, "Bear",     "SARS outbreak derailed nascent recovery",                 -1.0,   1.0,   3.0, "Pre-year: flat to +3% recovery. SARS hit in Feb was unpredicted; actual -3.2% big miss.", True),
    (2004,   3.6, "Bull",     "Recovery begins; global growth accelerates",               1.0,   3.0,   5.0, "DTZ/JLL: recovery +2 to +5% expected. Actual +3.6% in range.",                           True),
    (2005,   3.9, "Bull",     "Global liquidity boom; low rates supportive",               3.0,   5.0,   8.0, "Consensus: +3 to +8% continued recovery. Actual +3.9% at low end.",                      True),
    (2006,  10.2, "Bull",     "Credit boom accelerates; en-bloc cycle heats up",           4.0,   7.0,  10.0, "Bullish consensus +5 to +10%. Actual +10.2% hit top of range.",                          True),
    (2007,  31.2, "Bull",     "Peak — unprecedented en-bloc + credit frenzy",              8.0,  12.0,  18.0, "Most bullish: +10 to +18%. Actual +31.2% was the biggest upside miss on record.",        True),
    (2008, -24.9, "Crisis",   "Global Financial Crisis — Lehman collapse Sep 2008",        2.0,   5.0,  10.0, "Pre-year: +5 to +10%. GFC erupted mid-year; actual -25% shocked all.",                   True),
    (2009,   1.8, "Recovery", "Massive QE + near-zero rates; surprise recovery",          -15.0,  -8.0,  -2.0, "Consensus: -5 to -15% further decline. Actual +1.8% major positive surprise.",           True),
    (2010,  17.6, "Bull",     "Post-GFC boom; govt forced into Aug 2010 cooling",          4.0,   7.0,  10.0, "Most houses: +5 to +10%. Actual +17.6% 2nd biggest upside miss; triggered cooling.",     True),
    (2011,   5.9, "Cooling",  "Three cooling rounds in Jan, Aug, Dec 2011",                4.0,   7.0,  12.0, "Consensus: +5 to +12% despite cooling. Actual +5.9% at low end.",                        True),
    (2012,   2.8, "Cooling",  "ABSD introduced Jan 2012; foreign buying chilled",          0.0,   3.0,   5.0, "Post-ABSD consensus: +1 to +5% moderation. Actual +2.8% in line.",                      True),
    (2013,   1.1, "Cooling",  "TDSR introduced Jun 2013; leverage constrained",            1.0,   3.0,   5.0, "Consensus before TDSR: +2 to +5%. Post-TDSR outturn +1.1% below range.",                True),
    (2014,  -4.0, "Bear",     "Cooling measures fully bite; JLL flagged -8-10%/yr",       -8.0,  -5.0,  -2.0, "JLL: -8 to -10%/yr; Knight Frank: sustained decline. Actual -4% in range.",              True),
    (2015,  -3.7, "Bear",     "TDSR + ABSD fully felt; sustained bear market",            -3.0,  -1.5,   0.0, "Mild decline (-1 to -3%); actual -3.7% below range.",                                   False),
    (2016,  -3.1, "Bear",     "Prolonged correction; market bottoming",                   -3.0,  -1.5,   0.0, "Stabilisation / flat (-1 to 0%); actual -3.1% missed.",                                 False),
    (2017,   1.1, "Recovery", "Slow recovery begins; GLS bids pick up",                   -1.0,   0.5,   2.0, "Flat to marginal recovery (0 to +1%).",                                                  False),
    (2018,   7.9, "Bull",     "Surprise cooling measures Jul 2018",                        1.0,   3.0,   5.0, "Moderate recovery (+2 to +5%); actual +7.9% far beat.",                                  False),
    (2019,   2.7, "Cooling",  "Post-cooling moderation; measured growth",                  0.0,   2.0,   4.0, "Modest growth (+1 to +3%).",                                                             False),
    (2020,   2.2, "Recovery", "COVID — rates crash; defied all recession forecasts",      -5.0,  -2.5,   0.0, "Decline (-2 to -5%) given COVID; actual +2.2% massive beat.",                            False),
    (2021,  10.6, "Bull",     "Post-COVID boom; highest since 2007",                       2.0,   4.0,   6.0, "Recovery (+3 to +6%); actual +10.6% far beat consensus.",                                False),
    (2022,   8.6, "Bull",     "Rate hikes begin; Sep 2022 cooling round",                  3.0,   5.5,   8.0, "Continued growth (+4 to +8%); actual at top of range.",                                  False),
    (2023,   6.8, "Cooling",  "ABSD raised to 60% for foreigners Apr 2023",                3.0,   5.5,   8.0, "Moderate growth (+4 to +7%).",                                                           False),
    (2024,   3.9, "Stable",   "High rate environment; affordability drag",                  3.0,   5.0,   7.0, "Growth (+4 to +7%); actual 3.9% below mid.",                                            False),
    (2025,   3.4, "Stable",   "Tariff shock paused market; rate cuts support",              1.0,   3.0,   5.0, "Moderation (+1 to +5%); DBS 1-2%, others 3-5%.",                                       False),
]

REGIME_COLORS = {
    "Bull":     "#22c55e",
    "Crisis":   "#ef4444",
    "Bear":     "#f97316",
    "Recovery": "#60a5fa",
    "Cooling":  "#a78bfa",
    "Stable":   "#94a3b8",
}

df = pd.DataFrame(data, columns=[
    "year", "actual", "regime", "event",
    "fcst_low", "fcst_mid", "fcst_high",
    "consensus", "reconstructed"
])

df["delta"] = df["actual"] - df["fcst_mid"]
df["range_band"] = df["fcst_high"] - df["fcst_low"]

def get_verdict(row):
    if row.actual > row.fcst_high + 2:  return "Far beat"
    if row.actual > row.fcst_high:      return "Beat"
    if row.actual < row.fcst_low - 2:   return "Far miss"
    if row.actual < row.fcst_low:       return "Miss"
    if row.actual >= row.fcst_high - 0.5: return "Top range"
    return "In range"

VERDICT_COLORS = {
    "Far beat":  "#22c55e",
    "Beat":      "#86efac",
    "In range":  "#94a3b8",
    "Top range": "#fbbf24",
    "Miss":      "#f87171",
    "Far miss":  "#ef4444",
}

df["verdict"] = df.apply(get_verdict, axis=1)

# ─── HEADER ──────────────────────────────────────────────────────────────────
st.markdown("### 🏙️ Singapore Private Residential Property")
st.markdown("**URA PPI Annual % Change · 28-Year History · Forecast vs Actual**")
st.caption("Sources: URA PPI (actuals) · CBRE, Knight Frank, DBS, PropNex, OrangeTee/Realion, ERA (2015–2025 published) · 1998–2014 reconstructed from contemporaneous analyst commentary [R]")

# ─── SUMMARY METRICS ─────────────────────────────────────────────────────────
avg_delta   = df["delta"].mean()
beat_count  = len(df[df["actual"] > df["fcst_high"]])
in_range    = len(df[(df["actual"] >= df["fcst_low"]) & (df["actual"] <= df["fcst_high"])])
miss_count  = len(df[df["actual"] < df["fcst_low"]])
total       = len(df)

c1, c2, c3, c4 = st.columns(4)
with c1:
    color = "#22c55e" if avg_delta > 0 else "#f87171"
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Avg beat vs mid (all years)</div>
        <div class="metric-value" style="color:{color}">{avg_delta:+.1f}pp</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Beat forecast range</div>
        <div class="metric-value" style="color:#22c55e">{beat_count}/{total}</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Within forecast range</div>
        <div class="metric-value" style="color:#60a5fa">{in_range}/{total}</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Missed to downside</div>
        <div class="metric-value" style="color:#f87171">{miss_count}/{total}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── TABS ────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📊 Price History", "📋 Data Table", "🔍 Regime Signals"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: CHART
# ══════════════════════════════════════════════════════════════════════════════
with tab1:

    # Filters
    col_f1, col_f2, col_f3 = st.columns([2, 2, 3])
    with col_f1:
        year_range = st.slider("Year range", 1998, 2025, (1998, 2025))
    with col_f2:
        regimes = st.multiselect(
            "Filter regimes",
            options=list(REGIME_COLORS.keys()),
            default=list(REGIME_COLORS.keys())
        )
    with col_f3:
        show_band   = st.checkbox("Show forecast band", value=True)
        show_mid    = st.checkbox("Show consensus mid line", value=True)

    # Filter data
    dff = df[
        (df["year"] >= year_range[0]) &
        (df["year"] <= year_range[1]) &
        (df["regime"].isin(regimes))
    ]

    # Build chart
    fig = go.Figure()

    # ── Forecast band (shaded area) ──
    if show_band:
        fig.add_trace(go.Scatter(
            x=list(dff["year"]) + list(dff["year"])[::-1],
            y=list(dff["fcst_high"]) + list(dff["fcst_low"])[::-1],
            fill="toself",
            fillcolor="rgba(59,130,246,0.08)",
            line=dict(color="rgba(59,130,246,0.2)", width=1),
            name="Forecast Range",
            hoverinfo="skip",
        ))

    # ── Forecast mid line ──
    if show_mid:
        fig.add_trace(go.Scatter(
            x=dff["year"], y=dff["fcst_mid"],
            mode="lines",
            line=dict(color="#3b82f6", width=1.5, dash="dash"),
            name="Consensus Mid",
            hovertemplate="<b>%{x}</b><br>Consensus mid: %{y:.1f}%<extra></extra>",
        ))

    # ── Actual line ──
    fig.add_trace(go.Scatter(
        x=dff["year"], y=dff["actual"],
        mode="lines",
        line=dict(color="rgba(251,191,36,0.4)", width=1.5),
        showlegend=False,
        hoverinfo="skip",
    ))

    # ── Actual dots coloured by regime ──
    for regime, color in REGIME_COLORS.items():
        mask = dff["regime"] == regime
        sub  = dff[mask]
        if len(sub) == 0:
            continue
        # Pre-format customdata so Plotly hover renders correctly
        cd = sub.copy()
        cd["fcst_range"] = cd.apply(lambda r: f"{r.fcst_low:+.1f}% → {r.fcst_high:+.1f}%", axis=1)
        cd["delta_str"]  = cd["delta"].apply(lambda v: f"{v:+.1f}pp")
        cd["regime_str"] = regime

        fig.add_trace(go.Scatter(
            x=sub["year"],
            y=sub["actual"],
            mode="markers",
            name=regime,
            marker=dict(color=color, size=10, line=dict(color="#060c18", width=2)),
            customdata=cd[["event", "fcst_range", "delta_str", "verdict", "regime_str"]].values,
            hovertemplate=(
                "<b>%{x}  ·  %{customdata[4]}</b><br>"
                "%{customdata[0]}<br>"
                "<br>"
                "Actual: <b>%{y:+.1f}%</b><br>"
                "Forecast range: %{customdata[1]}<br>"
                "Delta vs mid: %{customdata[2]}<br>"
                "Verdict: %{customdata[3]}<br>"
                "<extra></extra>"
            ),
        ))

    # ── Zero line ──
    fig.add_hline(y=0, line_color="#1e3a5f", line_width=1.5)

    fig.update_layout(
        paper_bgcolor="#060c18",
        plot_bgcolor="#0a1120",
        font=dict(color="#cbd5e1", family="monospace", size=13),
        height=450,
        margin=dict(l=40, r=20, t=20, b=40),
        legend=dict(
            bgcolor="#0d1a2d",
            bordercolor="#1e2d45",
            borderwidth=1,
            font=dict(size=11),
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
        ),
        xaxis=dict(
            gridcolor="#0f1e35",
            tickmode="linear", dtick=2,
            tickangle=-45,
            tickfont=dict(color="#cbd5e1", size=12),
        ),
        yaxis=dict(
            gridcolor="#0f1e35",
            ticksuffix="%",
            zeroline=False,
            tickfont=dict(color="#cbd5e1", size=12),
        ),
        hovermode="x unified",
    )

    st.plotly_chart(fig, use_container_width=True)

    # ── Cycle annotations ──
    st.markdown("**Market cycles**")
    cycles = [
        ("AFC → SARS (1998–2003)",         "#ef4444", "Two deep crises. AFC wiped 45% in a single year — the all-time crash. 9/11 and SARS compounded a 6-year bear."),
        ("Pre-GFC Bull (2004–2007)",        "#22c55e", "Global credit super-cycle. 2007 +31% was the all-time peak, fuelled by en-bloc fever and regional capital inflows."),
        ("GFC & Post-GFC Boom (2008–2013)", "#60a5fa", "GFC crash -25%, then the fastest recovery in history. Ultra-low rates drove 2010 +18%; forced 3 cooling rounds."),
        ("TDSR/ABSD Bear (2013–2016)",      "#a78bfa", "Policy finally worked after 3 rounds. A 4-year bear despite a healthy economy — policy overrides fundamentals."),
        ("Policy-Constrained Bull (2017–2023)", "#fbbf24", "Gradual recovery, then COVID surprise. 2020 defied consensus entirely. 2021–22 hottest since 2007."),
        ("Deceleration (2024–)",            "#94a3b8", "Structurally slower growth as affordability bites. HDB upgrader demand is the backbone; foreign demand suppressed."),
    ]
    cols = st.columns(3)
    for i, (title, color, desc) in enumerate(cycles):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background:#0d1a2d; border-left:3px solid {color};
                        border-radius:8px; padding:12px 14px; margin-bottom:10px; min-height:110px">
                <div style="font-size:13px; font-weight:700; color:{color}; margin-bottom:6px">{title}</div>
                <div style="font-size:13px; color:#94a3b8; line-height:1.7">{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("""<div class="note-box">
        <b style="color:#fbbf24">[R] Reconstructed estimates (1998–2014):</b>
        Forecast bands for 1998–2014 are derived from contemporaneous analyst commentary,
        DTZ/JLL/Knight Frank/CBRE annual outlook reports, and media coverage of the time.
        They represent the documented direction of analyst thinking but should be treated
        as indicative, not verbatim published ranges. 2015–2025 are published consensus figures.
    </div>""", unsafe_allow_html=True)



# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: DATA TABLE
# ══════════════════════════════════════════════════════════════════════════════
with tab2:

    col_filter, col_year = st.columns([3, 2])
    with col_filter:
        verdict_filter = st.multiselect(
            "Filter by verdict",
            options=list(VERDICT_COLORS.keys()),
            default=list(VERDICT_COLORS.keys()),
        )
    with col_year:
        selected_year = st.selectbox(
            "Highlight year (shows detail card below)",
            options=["None"] + list(df["year"].astype(str)),
            index=0,
        )

    dft = df[df["verdict"].isin(verdict_filter)].copy()

    # ── Year detail card ──────────────────────────────────────────────────────
    if selected_year != "None":
        row = df[df["year"] == int(selected_year)].iloc[0]
        rc  = REGIME_COLORS.get(row.regime, "#94a3b8")
        vc  = VERDICT_COLORS.get(row.verdict, "#94a3b8")
        delta_color = "#22c55e" if row.delta > 0 else "#f87171"
        recon_badge = '<span style="font-size:10px;background:#fbbf2420;color:#fbbf24;border:1px solid #fbbf2444;padding:1px 7px;border-radius:10px">Reconstructed [R]</span>' if row.reconstructed else '<span style="font-size:10px;background:#3b82f620;color:#60a5fa;border:1px solid #3b82f644;padding:1px 7px;border-radius:10px">Published</span>'
        st.markdown(f"""
        <div style="background:#0d1a2d;border:1px solid {rc}55;border-left:4px solid {rc};
                    border-radius:10px;padding:16px 20px;margin-bottom:16px">
            <div style="display:flex;gap:20px;align-items:flex-start;flex-wrap:wrap">
                <div>
                    <div style="font-size:28px;font-weight:800;color:#f1f5f9;font-family:monospace">{int(row.year)}</div>
                    <span style="font-size:11px;padding:2px 9px;border-radius:20px;font-weight:700;
                                 background:{rc}20;color:{rc};border:1px solid {rc}44">{row.regime}</span>
                    &nbsp;{recon_badge}
                </div>
                <div style="flex:1;min-width:200px">
                    <div style="font-size:12px;color:#60a5fa;margin-bottom:6px">{row.event}</div>
                    <div style="font-size:11px;color:#64748b;line-height:1.6">{row.consensus}</div>
                </div>
                <div style="display:flex;gap:24px;flex-wrap:wrap">
                    <div>
                        <div style="font-size:10px;color:#334155;text-transform:uppercase">Actual</div>
                        <div style="font-size:24px;font-weight:700;font-family:monospace;
                                    color:{'#fbbf24' if row.actual >= 0 else '#f87171'}">
                            {row.actual:+.1f}%</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#334155;text-transform:uppercase">Forecast range</div>
                        <div style="font-size:16px;font-family:monospace;color:#3b82f6;margin-top:4px">
                            {row.fcst_low:+.1f}% to {row.fcst_high:+.1f}%</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#334155;text-transform:uppercase">Delta vs mid</div>
                        <div style="font-size:16px;font-family:monospace;color:{delta_color};margin-top:4px">
                            {row.delta:+.1f}pp</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#334155;text-transform:uppercase">Verdict</div>
                        <div style="margin-top:6px;display:inline-block;padding:3px 12px;border-radius:20px;
                                    font-size:12px;font-weight:700;background:{vc}20;color:{vc};
                                    border:1px solid {vc}44">{row.verdict}</div>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── HTML table (full colour control) ──────────────────────────────────────
    def regime_pill(regime):
        c = REGIME_COLORS.get(regime, "#94a3b8")
        return f'<span style="font-size:10px;padding:2px 8px;border-radius:10px;font-weight:700;background:{c}20;color:{c};border:1px solid {c}44;white-space:nowrap">{regime}</span>'

    def verdict_pill(verdict):
        c = VERDICT_COLORS.get(verdict, "#94a3b8")
        return f'<span style="font-size:10px;padding:2px 8px;border-radius:10px;font-weight:700;background:{c}20;color:{c};border:1px solid {c}44;white-space:nowrap">{verdict}</span>'

    def actual_cell(val):
        c = "#fbbf24" if val >= 0 else "#f87171"
        return f'<span style="color:{c};font-weight:700;font-family:monospace">{val:+.1f}%</span>'

    def delta_cell(val):
        c = "#22c55e" if val > 1 else "#f87171" if val < -1 else "#94a3b8"
        return f'<span style="color:{c};font-family:monospace">{val:+.1f}pp</span>'

    def num_cell(val, color="#94a3b8"):
        return f'<span style="color:{color};font-family:monospace">{val:+.1f}%</span>'

    headers = ["Year", "Regime", "Event", "Fcst Low", "Fcst Mid", "Fcst High", "Actual", "Delta", "Verdict", "Source"]
    header_html = "".join(
        f'<th style="padding:10px 12px;text-align:left;font-size:10px;letter-spacing:1px;'
        f'text-transform:uppercase;color:#94a3b8;background:#07111f;white-space:nowrap;font-size:12px">{h}</th>'
        for h in headers
    )

    rows_html = ""
    for i, row in dft.iterrows():
        is_selected = str(row.year) == selected_year
        bg = "#1e3a5f" if is_selected else ("#0a1423" if i % 2 == 0 else "#060c18")
        border = f"border-left:3px solid {REGIME_COLORS.get(row.regime,'#94a3b8')}" if is_selected else "border-left:3px solid transparent"
        source = "✦ Reconstructed" if row.reconstructed else "Published"
        source_color = "#fbbf24" if row.reconstructed else "#3b82f6"
        rows_html += f"""
        <tr style="background:{bg};{border};transition:background 0.15s">
            <td style="padding:9px 12px;font-family:monospace;font-weight:700;color:#f1f5f9;font-size:13px">{int(row.year)}</td>
            <td style="padding:9px 12px">{regime_pill(row.regime)}</td>
            <td style="padding:9px 12px;color:#94a3b8;font-size:12px;max-width:200px">{row.event}</td>
            <td style="padding:9px 12px;text-align:center">{num_cell(row.fcst_low)}</td>
            <td style="padding:9px 12px;text-align:center">{num_cell(row.fcst_mid, '#3b82f6')}</td>
            <td style="padding:9px 12px;text-align:center">{num_cell(row.fcst_high)}</td>
            <td style="padding:9px 12px;text-align:center">{actual_cell(row.actual)}</td>
            <td style="padding:9px 12px;text-align:center">{delta_cell(row.delta)}</td>
            <td style="padding:9px 12px;text-align:center">{verdict_pill(row.verdict)}</td>
            <td style="padding:9px 12px;font-size:12px;color:{source_color}">{source}</td>
        </tr>"""

    table_html = f"""
    <div style="overflow-x:auto;border:1px solid #1e2d45;border-radius:10px;overflow:hidden">
        <table style="width:100%;border-collapse:collapse;font-size:13px">
            <thead><tr>{header_html}</tr></thead>
            <tbody>{rows_html}</tbody>
        </table>
    </div>"""

    st.markdown(table_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Download button
    csv = dft.to_csv(index=False)
    st.download_button(
        label="⬇ Download as CSV",
        data=csv,
        file_name="sg_property_forecast_vs_actual.csv",
        mime="text/csv",
    )



# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: REGIME SIGNALS
# ══════════════════════════════════════════════════════════════════════════════
with tab3:

    st.markdown("""
    <div style="background:#0d1a2d; border-left:3px solid #3b82f6;
                border-radius:8px; padding:16px 20px; margin-bottom:20px">
        <div style="font-size:14px; font-weight:600; color:#60a5fa; margin-bottom:8px">
            How to detect regime shifts in Singapore property
        </div>
        <div style="font-size:12px; color:#64748b; line-height:1.7">
            Singapore's property market is <b style="color:#94a3b8">policy-constrained</b>,
            meaning classical momentum/mean-reversion models are regularly interrupted by
            government interventions. Regime shifts have two flavours:
            <b style="color:#22c55e">(1) demand-led shifts</b> driven by macro/rates/sentiment
            that analysts typically miss, and
            <b style="color:#a78bfa">(2) policy-induced shifts</b> that are partially telegraphed
            but whose magnitude is uncertain. When 4+ signals below flash in the same direction,
            a regime shift within 2–4 quarters is historically likely.
        </div>
    </div>
    """, unsafe_allow_html=True)

    signals = [
        ("📈", "Interest Rate Inflection", "High",
         "Central bank pivots (hike→cut or cut→hike) historically lead price regime changes by 2–4 quarters in Singapore. SORA/SOR movements are the most reliable leading indicator.",
         "2009 (GFC cuts → 2010 boom), 2022 (hikes → 2024 slowdown), 2024 (cuts → 2025 resilience)"),

        ("🏛️", "Policy Intervention Risk", "High",
         "New ABSD rounds, TDSR changes, or LTV tightening. Government typically acts after 3+ consecutive quarters of >2% QoQ gains. Watch for budget statements and MAS consultations.",
         "2013 TDSR → 2014-16 correction. 2018 surprise cooling → 2019 moderation. 2023 ABSD 60% → foreign demand collapse"),

        ("🔄", "Transaction Velocity", "Medium",
         "New home sales volumes lead price by ~2 quarters. Volume surges (>3,000 units/quarter) precede price. Volume collapse precedes price correction.",
         "2007 volume peak preceded 2008 crash. 2021 13,000 units preceded 2022 peak. 2014 cooling preceded 2015-16 decline"),

        ("🏗️", "Developer Land Bid Premiums", "Medium",
         "GLS tender price-to-reserve ratios >120% signal developer euphoria and future price support. Ratios <105% signal risk-off. Tracks 12–18 months ahead of completions.",
         "2017-18 aggressive GLS bids preceded 2018 price surge. 2020 cautious bids reflected COVID uncertainty before surprise recovery"),

        ("🏠", "HDB/Private Price Gap", "Medium",
         "Narrowing gap signals HDB upgrader demand approaching saturation or private unaffordability. Wide gap = pent-up upgrader demand. Current gap narrowing is a mild caution signal.",
         "2010-12: gap narrowed rapidly as upgraders flooded private market → cooling response. 2024-25: gap narrowing again"),

        ("🌏", "Foreign Capital Flows", "Low (post-2023)",
         "Singapore bank non-resident deposit growth, luxury CCR transactions by foreigners, and USD/SGD direction. Pre-2023 ABSD, foreign flows were ~15-20% of CCR demand.",
         "2011-13: surge in foreign buyers amplified CCR prices before ABSD targeted foreigners. Now structurally muted at 60% ABSD"),

        ("💳", "Mortgage Credit Conditions", "Medium",
         "MAS housing loan data (value of new loans granted) and TDSR headroom. Credit expansion >15% YoY typically precedes price acceleration.",
         "2024 housing loans +15% YoY supported 2025 demand. 2012-13 loan growth slowed post-ABSD/TDSR, preceding 2014-16 correction"),

        ("📦", "Completion Pipeline vs Demand", "Medium",
         "Units completing in next 4–6 quarters vs. household formation rate (~20K/yr). Supply glut (>15K completions) suppresses rents first, then prices. Current pipeline is thin.",
         "2016-17: large completions from 2013-14 launches added supply pressure. 2023-25: thin completions supported prices"),
    ]

    col1, col2 = st.columns(2)
    for i, (icon, name, weight, desc, examples) in enumerate(signals):
        weight_color = "#22c55e" if weight == "High" else "#fbbf24" if weight == "Medium" else "#94a3b8"
        card_html = f"""
        <div style="background:#0d1a2d; border:1px solid #1e2d45; border-radius:10px;
                    padding:16px; margin-bottom:12px">
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px">
                <span style="font-size:20px">{icon}</span>
                <div>
                    <div style="font-size:13px; font-weight:600; color:#e2e8f0">{name}</div>
                    <span style="font-size:10px; padding:2px 8px; border-radius:10px; font-weight:700;
                                 background:{weight_color}20; color:{weight_color};
                                 border:1px solid {weight_color}44">{weight} weight</span>
                </div>
            </div>
            <div style="font-size:12px; color:#94a3b8; line-height:1.7; margin-bottom:8px">{desc}</div>
            <div style="font-size:11px; color:#475569">
                <span style="color:#3b82f6">Examples: </span>{examples}
            </div>
        </div>"""
        if i % 2 == 0:
            col1.markdown(card_html, unsafe_allow_html=True)
        else:
            col2.markdown(card_html, unsafe_allow_html=True)

    # Current scorecard
    st.markdown("### Current Signal Scorecard — Early 2026")

    current_signals = [
        ("Interest Rate Inflection", "Bullish",  "#22c55e", "↑", "SORA at ~1.2% and falling toward 1% mid-2026; stimulative for demand"),
        ("Policy Intervention Risk", "Cautious", "#fbbf24", "→", "Record 9 consecutive years of gains; government on watch if growth > 5%/yr"),
        ("Transaction Velocity",     "Bullish",  "#22c55e", "↑", "2025 new home sales >10,000 — highest since 2021; strong pent-up demand"),
        ("Developer Land Bids",      "Bullish",  "#22c55e", "↑", "Aggressive GLS bids in 2024-25 support future price floors"),
        ("HDB/Private Gap",          "Cautious", "#fbbf24", "→", "Gap narrowing; HDB resale at record, reducing upgrader headroom"),
        ("Foreign Capital Flows",    "Muted",    "#f87171", "↓", "60% ABSD structurally suppresses foreign demand; no near-term change"),
        ("Mortgage Credit",          "Bullish",  "#22c55e", "↑", "Housing loans +17% YoY in H1 2025; credit expansion supports demand"),
        ("Supply Pipeline",          "Bullish",  "#22c55e", "↑", "Thin 2025-26 completions (~5-7K units) tightens resale supply"),
    ]

    sc1, sc2 = st.columns(2)
    for i, (name, reading, color, arrow, note) in enumerate(current_signals):
        card = f"""
        <div style="background:#07111f; border:1px solid {color}22; border-radius:8px;
                    padding:12px 14px; margin-bottom:8px">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px">
                <div style="font-size:12px; font-weight:600; color:#94a3b8">{name}</div>
                <span style="font-size:12px; padding:2px 10px; border-radius:10px; font-weight:700;
                             background:{color}20; color:{color}; border:1px solid {color}44">
                    {arrow} {reading}
                </span>
            </div>
            <div style="font-size:11px; color:#475569; line-height:1.5">{note}</div>
        </div>"""
        if i % 2 == 0:
            sc1.markdown(card, unsafe_allow_html=True)
        else:
            sc2.markdown(card, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#07111f; border-left:3px solid #22c55e; border-radius:8px;
                padding:14px 18px; margin-top:8px">
        <div style="font-size:13px; font-weight:600; color:#22c55e; margin-bottom:6px">
            Composite Signal: Moderately Bullish (5/8 positive)
        </div>
        <div style="font-size:12px; color:#64748b; line-height:1.7">
            The rate environment, thin supply pipeline, and strong volumes all point to continued
            price support in 2026. The two key risks are (1) a surprise policy intervention if
            prices accelerate past ~5% annually, and (2) a macro shock from tariffs/trade war
            dampening employment. Base case aligns with 3–4% consensus — but upside surprise
            is more likely than downside, consistent with the 28-year historical record.
        </div>
    </div>
    """, unsafe_allow_html=True)
