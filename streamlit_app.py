from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------
# App config
# -----------------------------
st.set_page_config(
    page_title="NY Mets Seasons",
    page_icon="Mets",
    layout="wide",
)

ROOT = Path(__file__).resolve().parent
SUMMARY_CSV = ROOT / "output" / "cleaned" / "NYM_after_cleaned_season_summary.csv"
FOCUS_YEARS = [1969, 1986, 1988, 1993, 2015]


@st.cache_data
def load_summary() -> pd.DataFrame:
    """Load already-cleaned season-level summary; no recompute here."""
    if not SUMMARY_CSV.exists():
        raise FileNotFoundError(f"Missing: {SUMMARY_CSV}")

    df = pd.read_csv(SUMMARY_CSV)
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)

    needed = [
        "season_score",
        "run_diff",
        "win_pct_calc",
        "top3_hr_share",
        "top3_ip_share",
        "one_run_rate",
        "extra_inn_rate",
        "max_win_streak",
        "max_loss_streak",
    ]
    for col in needed:
        if col not in df.columns:
            df[col] = pd.NA

    if "focus_tag" not in df.columns:
        df["focus_tag"] = "all_other_years"
    df["focus_tag"] = df["focus_tag"].fillna("all_other_years").astype(str)

    return df


# -----------------------------
# Sidebar filters
# -----------------------------
df = load_summary()

min_year, max_year = int(df["year"].min()), int(df["year"].max())
# sanity: year min/max should be 1962..2025.

st.sidebar.markdown("### Filters")
yr_low, yr_high = st.sidebar.slider(
    "Year range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
)

focus_only = st.sidebar.checkbox(
    "Show only focus seasons",
    value=False,
)

view = df[(df["year"] >= yr_low) & (df["year"] <= yr_high)].copy()
if focus_only:
    view = view[view["year"].isin(FOCUS_YEARS)].copy()

# -----------------------------
# Header
# -----------------------------
st.title("New York Mets Seasons: What Separates the Standouts?")
st.write(
    "Quick, print-friendly dashboard to see how Mets seasons stack up. "
    "Use the filters, hover points, and skim the notes for plain-English context."
)
st.markdown(
    "**Big takeaway:** The best Mets seasons mix steady pitching with timely hitting "
    "and avoid leaning on just a couple stars to carry everything."
)

with st.expander("What these terms mean (plain English)"):
    st.markdown(
        "- **Run differential** = runs scored minus runs allowed. Big positive numbers usually mean a strong team.\n"
        "- **Star-heavy** = a few players produce a huge share of the team's results.\n"
        "- **Depth-heavy** = production is spread across more players (less fragile across 162 games).\n"
        "- **Top-3 HR share** = how much of the team's homers came from the top 3 home-run hitters.\n"
        "- **Top-3 IP share** = how much of the team's innings came from the top 3 pitchers.\n"
        "- Bigger bubbles = higher win%.\n"
    )

st.divider()

# -----------------------------
# Layout
# -----------------------------
left, right = st.columns([1.1, 1.0])

# -----------------------------
# Chart A: Top seasons by Season Score
# -----------------------------
with left:
    st.subheader("A) Best Mets seasons (Season Score)")

    top_n = st.slider("How many seasons?", min_value=5, max_value=25, value=20)

    a = view.dropna(subset=["season_score"]).copy()
    a = a.sort_values("season_score", ascending=False).head(top_n).copy()
    a["year_str"] = a["year"].astype(str)
    a = a.sort_values("season_score", ascending=True)

    fig_a = px.bar(
        a,
        x="season_score",
        y="year_str",
        orientation="h",
        color="focus_tag",
        labels={
            "season_score": "Season Score (higher = stronger season)",
            "year_str": "Season",
            "focus_tag": "Season type",
        },
        title="Top seasons (by Season Score)",
    )
    fig_a.update_layout(margin=dict(l=10, r=10, t=60, b=10))
    st.plotly_chart(fig_a, use_container_width=True)

    st.caption(
        "What to look for: top seasons usually pair above-average offense with stingy pitching and a positive run gap."
    )

# -----------------------------
# Chart B: Star-heavy vs depth-heavy
# -----------------------------
with right:
    st.subheader("B) Star-heavy vs depth-heavy (bubble = win%)")

    b = view.dropna(subset=["top3_hr_share", "top3_ip_share"]).copy()

    fig_b = px.scatter(
        b,
        x="top3_hr_share",
        y="top3_ip_share",
        size="win_pct_calc",
        color="focus_tag",
        hover_data={
            "year": True,
            "season_score": True,
            "run_diff": True,
            "win_pct_calc": True,
            "top3_hr_share": ":.3f",
            "top3_ip_share": ":.3f",
        },
        labels={
            "top3_hr_share": "How much of the team's home runs came from the top 3 hitters",
            "top3_ip_share": "How much of the team's innings came from the top 3 pitchers",
            "win_pct_calc": "Win % (bubble size)",
            "focus_tag": "Season type",
        },
        title="Roster concentration (bigger bubble = higher win%)",
    )
    fig_b.update_layout(margin=dict(l=10, r=10, t=60, b=10))
    st.plotly_chart(fig_b, use_container_width=True)

    st.caption("Higher = more star-heavy. Lower = more balanced/depth.")

st.divider()

# -----------------------------
# Chart C: Focus season table (story-first columns)
# -----------------------------
st.subheader("C) Story seasons quick compare (1969, 1986, 1988, 1993, 2015)")

c = df[df["year"].isin(FOCUS_YEARS)].copy().sort_values("year")

# Put story-first columns
preferred = [
    "year",
    "focus_tag",
    "w",
    "l",
    "win_pct_calc",
    "run_diff",
    "season_score",
    "top3_hr_share",
    "top3_ip_share",
    "one_run_rate",
    "extra_inn_rate",
    "max_win_streak",
    "max_loss_streak",
]

cols = [col for col in preferred if col in c.columns] + [col for col in c.columns if col not in preferred]

st.dataframe(
    c[cols],
    use_container_width=True,
)

st.caption(
    "Tip: compare champs (1969, 1986) to the near-miss years (1988, 2015) and the bad year (1993). "
    "Look for (1) big run differential, (2) balance, and (3) less reliance on a tiny core."
)
