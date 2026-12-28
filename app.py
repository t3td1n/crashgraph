import streamlit as st
import hashlib
import hmac
import math
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="Crashtory V3.5",
    layout="wide"
)

# =====================================================================
# THEME (cyberpunk / matrix, minimalist)
# To change the accent colour, edit --neon below AND primaryColor in
# .streamlit/config.toml
# =====================================================================
THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;600;800&display=swap');

:root {
    --bg: #05080a;
    --panel: #0b1110;
    --line: #12352a;
    --neon: #00ff9c;
    --text: #b8f5d8;
    --muted: #5f7a6e;
}

/* ---------- base ---------- */
.stApp {
    background-color: var(--bg);
    background-image:
        linear-gradient(rgba(0,255,156,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,255,156,0.035) 1px, transparent 1px);
    background-size: 32px 32px;
    color: var(--text);
    font-family: 'JetBrains Mono', monospace;
}

/* subtle CRT scanlines */
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background: repeating-linear-gradient(
        0deg,
        rgba(0,0,0,0.18) 0px,
        rgba(0,0,0,0.18) 1px,
        transparent 1px,
        transparent 3px
    );
    z-index: 9999;
}

.block-container {
    max-width: 1100px;
    padding-top: 2.5rem;
}

/* hide streamlit chrome */
#MainMenu, footer,
[data-testid="stToolbar"],
[data-testid="stDecoration"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }

/* ---------- hero ---------- */
.ct-hero { margin-bottom: 2.2rem; }
.ct-tag {
    color: var(--muted);
    font-size: 0.72rem;
    letter-spacing: 0.3em;
}
.ct-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 3.2rem;
    font-weight: 800;
    color: var(--neon);
    letter-spacing: 0.12em;
    line-height: 1.1;
    margin: 0.3rem 0;
    text-shadow: 0 0 8px rgba(0,255,156,0.55), 0 0 28px rgba(0,255,156,0.25);
}
.ct-sub {
    color: var(--text);
    font-size: 0.95rem;
    opacity: 0.85;
}
.ct-cursor {
    color: var(--neon);
    animation: ct-blink 1s steps(1) infinite;
}
@keyframes ct-blink { 50% { opacity: 0; } }

/* ---------- section headers ---------- */
.ct-section {
    font-family: 'JetBrains Mono', monospace;
    color: var(--neon);
    font-size: 0.85rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    border-bottom: 1px solid var(--line);
    padding-bottom: 0.45rem;
    margin: 2rem 0 1rem 0;
}
.ct-section span { color: var(--muted); }

/* ---------- labels ---------- */
[data-testid="stWidgetLabel"] p {
    color: var(--muted) !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.72rem !important;
}

/* ---------- inputs ---------- */
[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="select"] > div {
    background: var(--panel) !important;
    border: 1px solid var(--line) !important;
    border-radius: 2px !important;
}
[data-baseweb="input"]:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--neon) !important;
    box-shadow: 0 0 0 1px var(--neon), 0 0 12px rgba(0,255,156,0.25) !important;
}
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background: var(--panel) !important;
    color: var(--neon) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* ---------- buttons ---------- */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: transparent;
    color: var(--neon);
    border: 1px solid var(--neon);
    border-radius: 2px;
    padding: 0.6rem 2.2rem;
    text-transform: uppercase;
    letter-spacing: 0.22em;
    font-weight: 600;
    transition: all 0.15s ease;
}
.stButton > button p,
.stFormSubmitButton > button p,
.stDownloadButton > button p {
    font-family: 'JetBrains Mono', monospace;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover,
.stButton > button:focus:not(:active) {
    background: var(--neon);
    color: var(--bg);
    border-color: var(--neon);
    box-shadow: 0 0 18px rgba(0,255,156,0.55);
}
.stButton > button:hover p,
.stFormSubmitButton > button:hover p,
.stDownloadButton > button:hover p { color: var(--bg) !important; }
.stButton > button:active { transform: translateY(1px); }

/* ---------- metrics ---------- */
[data-testid="stMetric"] {
    background: var(--panel);
    border: 1px solid var(--line);
    border-left: 2px solid var(--neon);
    border-radius: 2px;
    padding: 0.9rem 1rem;
}
[data-testid="stMetricLabel"] p {
    color: var(--muted) !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.7rem !important;
}
[data-testid="stMetricValue"] {
    color: var(--neon) !important;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    text-shadow: 0 0 10px rgba(0,255,156,0.35);
}

/* ---------- progress bar ---------- */
.stProgress > div > div > div > div {
    background: var(--neon) !important;
    box-shadow: 0 0 10px var(--neon);
}

/* ---------- alerts & tables ---------- */
[data-testid="stAlert"] {
    background: var(--panel) !important;
    border: 1px solid var(--line);
    border-radius: 2px;
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 2px;
}

/* ---------- expander ---------- */
[data-testid="stExpander"] {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 2px;
}

/* ---------- scrollbar ---------- */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--line); }
::-webkit-scrollbar-thumb:hover { background: var(--neon); }

/* ---------- footer ---------- */
.ct-foot {
    color: var(--muted);
    font-size: 0.7rem;
    letter-spacing: 0.25em;
    text-align: center;
    margin-top: 3rem;
    opacity: 0.7;
}
</style>
"""

st.markdown(THEME_CSS, unsafe_allow_html=True)

# Palette for charts (matches CSS vars)
NEON = "#00ff9c"
MUTED = "#5f7a6e"
TEXT = "#b8f5d8"
PANEL = "#0b1110"
LINE = "#12352a"
AMBER = "#ffb000"
MAGENTA = "#ff2bd6"
CYAN = "#00d0ff"


def section(num, label, color=None):
    style = (f' style="color:{color}; border-top:1px solid {color}55; '
             f'border-bottom-color:{color}55; padding-top:0.9rem; margin-top:3rem;"'
             if color else "")
    st.markdown(
        f'<div class="ct-section"{style}><span>{num}</span> // {label}</div>',
        unsafe_allow_html=True
    )


st.markdown(
    """
    <div class="ct-hero">
        <div class="ct-tag">SYS://CRASHTORY  v3.5</div>
        <div class="ct-title">CRASHTORY</div>
        <div class="ct-sub">> stake crash history generator<span class="ct-cursor">_</span></div>
    </div>
    """,
    unsafe_allow_html=True
)

# =====================================================================
# INPUTS
# =====================================================================
section("01", "Input")

latest_hash = st.text_input("Latest Hash", placeholder="paste 64-character hash")
seed = st.text_input("Seed", placeholder="paste seed")

section("02", "Reference Time (UTC)")

col1, col2 = st.columns(2)
with col1:
    known_date = st.date_input("Date of Latest Hash")
with col2:
    known_time = st.time_input("Time of Latest Hash", step=1)

section("03", "Options")

rounds = st.number_input(
    "Number of historical outputs",
    min_value=1,
    max_value=200000,
    value=10000
)

o1, o2, o3 = st.columns(3)
with o1:
    generate_timestamps = st.checkbox("Estimated Timestamps", value=True)
with o2:
    show_hashes = st.checkbox("Show Hashes", value=False)
with o3:
    show_timeline = st.checkbox("Show Timeline", value=True)

st.write("")


# =====================================================================
# CORE MATH (unchanged)
# =====================================================================
def calculate_multiplier(hash_value, seed_value):
    digest = hmac.new(
        hash_value.encode(),
        seed_value.encode(),
        hashlib.sha256
    ).hexdigest()

    value = int(digest[:8], 16)

    # Stake shows instant crashes as 1.00x, never below
    return max(1.0, ((2 ** 32) / (value + 1)) * 0.99)


# --- Duration formula ---
# Originally fitted on 3,147 real rounds across 3 days.
# DURATION_DELAY recalibrated on 1,041 matched real rounds (Nov 20-21, 2026):
# the old value drifted ~0.031s per round (-32s after 1,040 rounds).
# DURATION_K unchanged (error was constant regardless of multiplier).
DURATION_DELAY = 11.508714            # launch-pad seconds before liftoff
DURATION_K = 0.059885340656503055     # growth rate per second


def estimate_round_duration(multiplier):
    growth_time = math.log(max(multiplier, 1)) / DURATION_K
    return DURATION_DELAY + growth_time


# =====================================================================
# GENERATION
# =====================================================================
def generate_rounds(start_hash, seed_value, n_rounds, anchor_time, with_ts):
    current_hash = start_hash.strip().lower()
    current_time = anchor_time

    hashes, multipliers, times = [], [], []

    progress = st.progress(0)
    step = max(1, n_rounds // 100)

    for i in range(n_rounds):
        multiplier = calculate_multiplier(current_hash, seed_value)

        # Round 0 is the anchor; each older round steps back by its own duration
        if with_ts and i > 0:
            current_time -= timedelta(seconds=estimate_round_duration(multiplier))

        hashes.append(current_hash)
        multipliers.append(multiplier)
        times.append(current_time if with_ts else None)

        current_hash = hashlib.sha256(current_hash.encode()).hexdigest()

        if i % step == 0:
            progress.progress(min((i + 1) / n_rounds, 1.0))

    progress.progress(1.0)
    return hashes, multipliers, times, current_time


# =====================================================================
# INDICATORS
# =====================================================================
def expected_hit_prob(target):
    # From the formula: P(m >= x) ≈ 0.99 / x
    return min(1.0, 0.99 / target)


def drought_quantile(pe, q):
    """Drought length k such that P(drought >= k) <= 1 - q."""
    if pe >= 1:
        return 0
    return math.ceil(math.log(1 - q) / math.log(1 - pe))


def expected_longest_drought(n, pe):
    """Approximate expected longest run of misses in n rounds."""
    if pe >= 1 or n * pe <= 1:
        return 0
    return math.log(n * pe) / -math.log(1 - pe)


def short_drought_streaks(mult, drought, target, limit, start=0):
    """Runs of consecutive droughts shorter than `limit`, oldest -> newest.

    A drought is the number of misses before a hit (0 for back-to-back hits).
    A run is complete only if a long drought (>= limit) sits on both sides.
    Returns (complete_runs, current_open_run).
    """
    mult = np.asarray(mult, dtype=float)
    drought = np.asarray(drought, dtype=int)

    complete, run = [], 0
    bounded = False  # have we seen a long drought to start a run from?

    hit_rows = np.flatnonzero(mult >= target)
    for i in hit_rows[hit_rows >= start]:
        # value on the row before the hit = the peak of that drought
        if i > 0:
            length = 0 if mult[i - 1] >= target else drought[i - 1]
        else:
            length = 0

        # the oldest drought in the data is cut off, so a short one is unknown
        if i == hit_rows[0] and length < limit:
            continue

        if length >= limit:
            if bounded and run:
                complete.append(run)
            run, bounded = 0, True
        else:
            run += 1

    # an unfinished drought that already reached the limit also ends the run
    if len(drought) and drought[-1] >= limit:
        if bounded and run:
            complete.append(run)
        run = 0

    return complete, run


def long_drought_gaps(mult, drought, target, limit, start=0):
    """Stretches between long droughts (>= limit), oldest -> newest.

    A stretch starts at the hit that ends a long drought and stops when the
    next drought reaches `limit`. Returns (complete, open_from): complete is
    a list of (start_row, stop_row, hits_inside); open_from is the row where
    the running stretch began, or None.
    """
    hit_rows = np.flatnonzero(np.asarray(mult) >= target)
    complete, open_from = [], None
    for c in np.flatnonzero(np.asarray(drought) == limit):
        if open_from is not None:
            inside = int(((hit_rows > open_from) & (hit_rows < c)).sum())
            complete.append((open_from, int(c), inside))
        later = hit_rows[hit_rows > c]
        open_from = int(later[0]) if len(later) and later[0] >= start else None
    return complete, open_from


def format_span(delta):
    minutes = int(delta.total_seconds() // 60)
    days, minutes = divmod(minutes, 1440)
    hours, minutes = divmod(minutes, 60)
    return (f"{days}d " if days else "") + f"{hours}h {minutes}m"


SUM_FRAMES = {
    "1m": "1min", "5m": "5min", "15m": "15min", "30m": "30min",
    "1h": "1h", "4h": "4h", "1D": "1D", "1W": "W-MON", "1M": "MS",
}


def sum_by_frame(view, frame):
    """Sum and count of multipliers per time bucket, placed mid-bucket."""
    agg = view.set_index("time")["mult"].resample(
        SUM_FRAMES[frame], label="left", closed="left").agg(["sum", "count"])
    step = pd.tseries.frequencies.to_offset(SUM_FRAMES[frame])
    agg["start"] = agg.index
    agg["width"] = (agg.index + step) - agg.index
    agg["mid"] = agg.index + agg["width"] / 2
    return agg[agg["count"] > 0]


def add_sum_trace(fig, agg, row, overlap, log_sum):
    common = dict(
        x=agg["mid"], y=agg["sum"], name="Sum of multipliers",
        customdata=np.column_stack(
            [agg["start"].dt.strftime("%b %d %H:%M"), agg["count"]]),
        hovertemplate="From %{customdata[0]}<br>Sum: %{y:,.0f}x<br>"
                      "Rounds: %{customdata[1]}<extra></extra>",
    )
    # thousands of bars are too thin to see and slow to draw
    if len(agg) > 2000:
        trace = go.Scattergl(mode="lines", line=dict(color=CYAN, width=1),
                             opacity=0.6 if overlap else 1, **common)
    else:
        trace = go.Bar(
            width=agg["width"].dt.total_seconds() * 900,  # 90% of bucket, in ms
            marker=dict(color=CYAN, line_width=0),
            opacity=0.4 if overlap else 0.9, **common)
    fig.add_trace(trace, row=row, col=1, secondary_y=overlap)
    fig.update_yaxes(type="log" if log_sum else "linear",
                     row=row, col=1, secondary_y=overlap)
    if overlap:
        fig.update_yaxes(showgrid=False, title_text="Sum", row=row, col=1,
                         secondary_y=True)


def compute_indicators(chrono, target):
    out = chrono.copy()

    # Rounds since last hit (0 on a hit round)
    hits = (out["mult"] >= target).astype(float)
    grp = hits.cumsum()
    drought = hits.groupby(grp).cumcount()
    drought[grp == 0] += 1  # misses before the very first hit
    out["drought"] = drought

    return out


def build_figure(view, target, pe, log_y, connect, has_ts,
                 agg=None, overlap=False, log_sum=True):
    x = view["time"] if has_ts else view["round"]

    if agg is None:
        titles = ["MULTIPLIER", "DROUGHT (ROUNDS SINCE TARGET)"]
        heights, overlap = [0.6, 0.4], False
    elif overlap:
        titles = ["MULTIPLIER", "DROUGHT + SUM OF MULTIPLIERS"]
        heights = [0.45, 0.55]
    else:
        titles = ["MULTIPLIER", "DROUGHT (ROUNDS SINCE TARGET)", "SUM OF MULTIPLIERS"]
        heights = [0.4, 0.3, 0.3]

    fig = make_subplots(
        rows=len(titles),
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.06,
        row_heights=heights,
        subplot_titles=titles,
        specs=[[{"secondary_y": overlap and i == 1}] for i in range(len(titles))],
    )
    # Style subplot titles before adding any line annotations
    fig.update_annotations(font=dict(color=MUTED, size=10))

    # ---------- main series ----------
    hit_mask = (view["mult"] >= target).to_numpy()
    fig.add_trace(
        go.Scattergl(
            x=x,
            y=view["mult"],
            mode="lines+markers" if connect else "markers",
            marker=dict(size=4, color=np.where(hit_mask, NEON, MUTED)),
            line=dict(width=0.6, color="rgba(95,122,110,0.4)"),
            customdata=view["round"],
            hovertemplate="Round %{customdata}<br>%{y:.2f}x<extra></extra>",
            name="Multiplier",
        ),
        row=1, col=1,
    )

    # Drawn as a trace (not a shape) so it behaves correctly on log axes
    fig.add_trace(
        go.Scattergl(
            x=x, y=np.full(len(view), target), mode="lines",
            name=f"Target {target:.2f}x",
            line=dict(color=AMBER, width=1, dash="dash"), hoverinfo="skip",
        ),
        row=1, col=1,
    )

    # ---------- drought panel ----------
    for q, lbl in [(0.5, "p50"), (0.95, "p95"), (0.99, "p99")]:
        k = drought_quantile(pe, q)
        fig.add_hline(
            y=k, line=dict(color=MUTED, dash="dot", width=1),
            annotation_text=f"{lbl} = {k}",
            annotation_font=dict(color=MUTED, size=10),
            annotation_position="top left", row=2, col=1,
        )
    fig.add_trace(
        go.Scattergl(
            x=x, y=view["drought"], mode="lines",
            name="Drought", line=dict(color=MAGENTA, width=1),
            hovertemplate="Rounds since ≥target: %{y}<extra></extra>",
        ),
        row=2, col=1,
    )

    if agg is not None:
        add_sum_trace(fig, agg, 2 if overlap else 3, overlap, log_sum)

    # ---------- layout ----------
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=PANEL,
        font=dict(family="JetBrains Mono, monospace", color=TEXT, size=11),
        height=650 if agg is None or overlap else 850,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(
            orientation="h", y=1.02, x=0, yanchor="bottom",
            bgcolor="rgba(0,0,0,0)", font=dict(size=10),
        ),
        hovermode="closest",
    )
    fig.update_xaxes(
        gridcolor=LINE, zeroline=False,
        showspikes=True, spikemode="across",
        spikecolor=MUTED, spikethickness=1,
    )
    fig.update_yaxes(gridcolor=LINE, zeroline=False)

    if log_y:
        fig.update_yaxes(type="log", row=1, col=1)

    if not has_ts:
        # Round 1 = newest, keep newest on the right
        fig.update_xaxes(autorange="reversed")

    return fig


def render_chart_section(multipliers, times, has_ts):
    n = len(multipliers)

    form = st.form("plot_form")
    c1, c2, c3 = form.columns(3)
    with c1:
        plot_n = st.number_input(
            "Rounds to plot (most recent)",
            min_value=1, max_value=n, value=min(n, 10000),
            help="How many of the newest rounds to show on the chart.",
        )
    with c2:
        target = st.number_input(
            "Target multiplier",
            min_value=1.01, max_value=1_000_000.0,
            value=1000.0, step=0.5, format="%.2f",
            help="The cash-out point you care about. Green dots = rounds that reached it.",
        )
    with c3:
        log_y = st.checkbox(
            "Log scale (Y)", value=True,
            help="Stretches the Y axis so huge rounds don't squash everything else.",
        )
        connect = st.checkbox("Connect points", value=False)

    limit = form.number_input(
        "Short drought = fewer than (rounds)",
        min_value=1, max_value=1_000_000, value=2000, step=100,
        help="Counts how many droughts below this happen in a row, between two longer ones.",
    )
    if form.form_submit_button("Plot"):
        st.session_state["plotted"] = True
    if not st.session_state.get("plotted"):
        st.caption("Set your values, then click Plot.")
        return

    pe = expected_hit_prob(target)

    # Chronological order (oldest -> newest). Indicators are computed on the
    # FULL history, then sliced, so the plotted window has no warm-up gap.
    chrono = pd.DataFrame({
        "round": np.arange(n, 0, -1),
        "mult": np.array(multipliers[::-1], dtype=float),
    })
    if has_ts:
        chrono["time"] = pd.to_datetime(times[::-1])

    ind = compute_indicators(chrono, target)
    view = ind.iloc[-int(plot_n):]

    # ---------- summary metrics ----------
    longest = int(view["drought"].max())
    exp_long = expected_longest_drought(len(view), pe)

    m2, m3 = st.columns(2)
    with m2:
        st.metric(
            "Current Drought",
            f"{int(view['drought'].iloc[-1])}",
            f"p95 = {drought_quantile(pe, 0.95)}",
            delta_color="off",
            help="Misses in a row right now. A long drought does NOT make a hit 'due'.",
        )
    with m3:
        st.metric(
            "Longest Drought (view)",
            f"{longest}",
            f"expected ≈ {exp_long:.0f}",
            delta_color="off",
            help="Worst losing streak in the chart vs how long the worst streak normally is.",
        )

    # ---------- short-drought streaks ----------
    # Use full history so the first drought in view keeps its true length,
    # then only count hits that fall inside the plotted window
    start = len(ind) - len(view)
    mults = ind["mult"].to_numpy()
    droughts = ind["drought"].to_numpy()
    runs, open_run = short_drought_streaks(
        mults, droughts, target, int(limit), start)

    s1, s2, s3 = st.columns(3)
    with s1:
        st.metric(
            f"Avg streak of droughts <{int(limit):,}",
            f"{np.mean(runs):.1f}" if runs else "n/a",
            f"from {len(runs)} complete streak(s)",
            delta_color="off",
        )
    with s2:
        st.metric("Longest complete streak", max(runs) if runs else "n/a")
    with s3:
        st.metric(
            "Current streak", open_run,
            help="Short droughts since the last long one. Not included in the average.",
        )
    if runs:
        st.caption(
            "Streaks (oldest → newest): " + ", ".join(map(str, runs))
            + f"  |  Current (still running): {open_run}"
        )
    else:
        st.caption(
            "No complete streak yet. It needs two long droughts with short ones "
            "between them: plot more rounds or lower the limit."
        )

    # ---------- time between long droughts ----------
    gaps, open_from = long_drought_gaps(mults, droughts, target, int(limit), start)
    last = len(ind) - 1

    g1, g2 = st.columns(2)
    with g1:
        if open_from is not None:
            rounds_since = f"{last - open_from:,} rounds"
            value = (format_span(ind["time"].iloc[last] - ind["time"].iloc[open_from])
                     if has_ts else rounds_since)
            st.metric(
                f"Current: no {int(limit):,} wait for", value,
                rounds_since if has_ts else None, delta_color="off",
                help="Time since the hit that ended the last long drought, up to your latest round.",
            )
        else:
            st.metric(
                f"Current: no {int(limit):,} wait for",
                "In one now" if droughts[-1] >= limit else "n/a",
                help="n/a means no long drought ended in the plotted rounds.",
            )
    with g2:
        if gaps and has_ts:
            spans = [ind["time"].iloc[b] - ind["time"].iloc[a] for a, b, _ in gaps]
            value = format_span(sum(spans, pd.Timedelta(0)) / len(spans))
        elif gaps:
            value = f"{np.mean([b - a for a, b, _ in gaps]):,.0f} rounds"
        else:
            value = "n/a"
        st.metric(f"Average time between {int(limit):,} waits", value)

    if gaps:
        rows = []
        for a, b, inside in gaps:
            row = {}
            if has_ts:
                row["From (UTC)"] = ind["time"].iloc[a].strftime("%b %d %H:%M")
                row["To (UTC)"] = ind["time"].iloc[b].strftime("%b %d %H:%M")
                row["Time taken"] = format_span(ind["time"].iloc[b] - ind["time"].iloc[a])
            row["Rounds"] = b - a
            row["Short streak"] = inside
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), hide_index=True)

    agg, overlap, log_sum = None, False, True
    if has_ts:
        frame = st.radio("Sum time frame", list(SUM_FRAMES), index=4, horizontal=True)
        t1, t2 = st.columns(2)
        with t1:
            overlap = st.checkbox("Overlap drought and sum", value=False)
        with t2:
            log_sum = st.checkbox("Log scale (sum)", value=True)
        agg = sum_by_frame(view, frame)
    else:
        st.caption("Tick Estimated Timestamps to see the sum chart.")

    fig = build_figure(view, target, pe, log_y, connect, has_ts,
                       agg, overlap, log_sum)
    st.plotly_chart(
        fig,
        config={"displaylogo": False, "scrollZoom": True},
    )

    st.caption("Rounds are independent, so past droughts don't predict the next round.")


# =====================================================================
# GENERATE -> store in session_state so widget changes don't wipe results
# =====================================================================
if st.button("Generate"):

    if not latest_hash.strip():
        st.error("Latest hash is required.")
        st.stop()

    if not seed.strip():
        st.error("Seed is required.")
        st.stop()

    parsed_timestamp = datetime.combine(known_date, known_time)

    hashes, multipliers, times, earliest = generate_rounds(
        latest_hash, seed, int(rounds), parsed_timestamp, generate_timestamps
    )

    st.session_state["plotted"] = False
    st.session_state["results"] = dict(
        hashes=hashes,
        multipliers=multipliers,
        times=times,
        has_ts=generate_timestamps,
        anchor=parsed_timestamp,
        earliest=earliest,
    )


# =====================================================================
# RENDER RESULTS
# =====================================================================
res = st.session_state.get("results")

if res:
    multipliers = res["multipliers"]
    times = res["times"]
    has_ts = res["has_ts"]
    n = len(multipliers)

    df = pd.DataFrame({
        "Round": range(1, n + 1),
        "Timestamp": [
            t.strftime("%Y-%m-%d %H:%M:%S") if t is not None else ""
            for t in times
        ],
        "Hash": res["hashes"],
        "Multiplier": [f"{int(m * 100) / 100:.2f}x" for m in multipliers],
    })

    if not show_hashes:
        df = df.drop(columns=["Hash"])

    def color_multiplier(val):
        num = float(str(val).replace("x", ""))
        if num >= 2:
            return "color: #00ff9c; font-weight: bold;"
        return "color: #5f7a6e;"


    st.success(f"> {n:,} rounds generated")

    if show_timeline and has_ts:
        section("04", "Timeline")
        span = res["anchor"] - res["earliest"]
        t1, t2, t3 = st.columns(3)
        with t1:
            st.metric("Latest Timestamp", res["anchor"].strftime("%Y-%m-%d %H:%M"))
        with t2:
            st.metric("Earliest Estimate", res["earliest"].strftime("%Y-%m-%d %H:%M"))
        with t3:
            st.metric("Estimated Timespan", str(span).split(".")[0])

    section("05", "Drought Tracker", "#ffd24a")
    render_chart_section(multipliers, times, has_ts)

    section("06", "Historical Outputs", CYAN)
    pages = math.ceil(n / 5000)
    page = 1
    if pages > 1:
        page = st.number_input(
            f"Page (1 = newest, {pages} = oldest)",
            min_value=1, max_value=pages, value=1,
        )
    shown = df.iloc[(page - 1) * 5000: page * 5000]
    st.caption(f"Rounds {shown['Round'].iloc[0]:,} to {shown['Round'].iloc[-1]:,} of {n:,}")
    st.dataframe(
        shown.style.map(color_multiplier, subset=["Multiplier"]),
        hide_index=True,
    )

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        f"Download CSV ({len(df):,} rounds)", csv, f"crashtory_{len(df)}_rounds.csv", "text/csv")

st.markdown(
    '<div class="ct-foot">CRASHTORY // END OF LINE</div>',
    unsafe_allow_html=True
)
