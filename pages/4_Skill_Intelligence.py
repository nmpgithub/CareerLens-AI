"""
CareerLens AI — Skill Intelligence Page
Market demand explorer, personalized market fit,
matched skills, skill gaps, and priority recommendations.
"""

import os
import sys
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# PATH + PAGE CONFIG
# ============================================================

sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(__file__)
    ),
)

st.set_page_config(
    page_title="Skill Intelligence | CareerLens AI",
    page_icon=":material/insights:",
    layout="wide",
)


# ============================================================
# CAREERLENS IMPORTS
# ============================================================

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    skill_chips,
    score_display,
    empty_state,
    notice,
    pill,
    style_chart,
    CHART,
    card_grid,
)

from core.market_service import get_role_market_df

from core.extended_roles import (
    SUPPORTED_ROLES,
    get_extended_roles_df,
)

from core.models import CareerLensState


# ============================================================
# GLOBAL UI
# ============================================================

inject_css()
sidebar_branding()


# ============================================================
# HERO
# ============================================================

page_header(
    "Skill Intelligence",
    "Explore role-specific skill demand from CareerLens market data, compare it "
    "with your resume and find the skills with the greatest impact on your career readiness.",
)


# ============================================================
# HELPERS
# ============================================================

def get_role_data(role: str) -> pd.DataFrame:
    """
    Load role market intelligence.

    Primary dataset is preferred.
    Extended role dataset is used as fallback.
    """

    base_df = get_role_market_df(role)

    if base_df is not None and not base_df.empty:
        return base_df.copy()

    ext_df = get_extended_roles_df()

    if (
        ext_df is not None
        and not ext_df.empty
        and "Role" in ext_df.columns
    ):
        return ext_df[
            ext_df["Role"] == role
        ].copy()

    return pd.DataFrame()


def clean_market_df(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize market dataset columns for UI use."""

    if df is None or df.empty:
        return pd.DataFrame()

    result = df.copy()

    if "Demand_Percentage" in result.columns:
        result["Demand_Percentage"] = pd.to_numeric(
            result["Demand_Percentage"],
            errors="coerce",
        ).fillna(0)

    for column in [
        "Standardized_Skill",
        "Skill_Category",
        "Demand_Level",
    ]:
        if column in result.columns:
            result[column] = (
                result[column]
                .astype(str)
                .str.strip()
            )

    return result


def is_scored_skill(value) -> bool:
    return str(value).strip().lower() in {
        "yes",
        "true",
        "1",
        "y",
    }


def learning_priority(demand_percentage: float) -> str:
    """
    User-friendly learning priority based on
    market demand percentage.
    """

    demand = float(demand_percentage or 0)

    if demand >= 25:
        return "High"

    if demand >= 15:
        return "Medium"

    return "Lower"


def priority_reason(demand_percentage: float) -> str:

    demand = float(demand_percentage or 0)

    if demand >= 25:
        return "High market relevance"

    if demand >= 15:
        return "Moderate market relevance"

    return "Supporting role skill"


# ============================================================
# MARKET EXPLORER
# ============================================================

section_header(
    "",
    "Role skill demand map",
    (
        "Explore the skills employers commonly expect for a role "
        "and compare their relative demand."
    ),
)


# One filter card: role, demand level and skill category.
filter_box = st.container(border=True)

with filter_box:

    role_col, filter_col1, filter_col2 = st.columns(3)


# ============================================================
# ROLE
# ============================================================

with role_col:

    explore_role = st.selectbox(
        "Select Role to Explore",
        SUPPORTED_ROLES,
        key="skill_intelligence_role",
    )


# ============================================================
# LOAD ROLE DATA
# ============================================================

role_df = clean_market_df(
    get_role_data(explore_role)
)


if not role_df.empty:

    available_categories = sorted(
        [
            value
            for value in role_df[
                "Skill_Category"
            ].dropna().unique().tolist()
            if str(value).strip()
        ]
    )

    role_demand_levels = (
        role_df[
            "Demand_Level"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    available_demand_levels = [
        level
        for level in [
            "High",
            "Medium",
            "Low",
        ]
        if level in role_demand_levels
    ]

    if not available_demand_levels:
        available_demand_levels = [
            "High",
            "Medium",
            "Low",
        ]

else:

    available_categories = []

    available_demand_levels = [
        "High",
        "Medium",
        "Low",
    ]


# ============================================================
# FILTERS
# ============================================================

with filter_col1:

    demand_filter = st.multiselect(
        "Filter by Demand Level",
        available_demand_levels,
        default=available_demand_levels,
        key="skill_demand_filter",
    )


with filter_col2:

    category_filter = st.multiselect(
        "Filter by Skill Category",
        available_categories,
        default=[],
        placeholder="All categories",
        key="skill_category_filter",
    )


with filter_box:

    st.caption(
        "The demand level and category filters apply to the demand chart. "
        "Top market skills always shows the role's highest-demand scored skills."
    )


# ============================================================
# FILTER DATA
# ============================================================

filtered_df = role_df.copy()


if not filtered_df.empty:

    if demand_filter:

        filtered_df = filtered_df[
            filtered_df[
                "Demand_Level"
            ].isin(
                demand_filter
            )
        ]

    if category_filter:

        filtered_df = filtered_df[
            filtered_df[
                "Skill_Category"
            ].isin(
                category_filter
            )
        ]


# ============================================================
# TOP MARKET SKILLS
# ============================================================

if not role_df.empty:

    top_df = role_df.copy()

    if "Use_In_Fit_Score" in top_df.columns:

        top_df = top_df[
            top_df[
                "Use_In_Fit_Score"
            ].apply(
                is_scored_skill
            )
        ]

    top_df = (
        top_df
        .sort_values(
            "Demand_Percentage",
            ascending=False,
        )
        .head(5)
    )

    if not top_df.empty:

        section_header("", "Top market skills", "")

        top_cards = []

        for _, row in top_df.iterrows():

            skill = str(
                row.get(
                    "Standardized_Skill",
                    ""
                )
            )

            category = str(
                row.get(
                    "Skill_Category",
                    ""
                )
            )

            demand = float(
                row.get(
                    "Demand_Percentage",
                    0
                )
            )

            # One card per skill: name, category, demand.
            top_cards.append(
                '<div class="cl-card cl-stack">'
                '<div>'
                f'<div class="cl-card-title cl-wrap">{escape(skill)}</div>'
                f'<div class="cl-small cl-muted cl-wrap">{escape(category)}</div>'
                '</div>'
                '<div>'
                f'<div class="cl-stat-value">{demand:.0f}%</div>'
                '<div class="cl-stat-label">Market demand</div>'
                '</div>'
                '</div>'
            )

        st.html(card_grid(top_cards))


# ============================================================
# MARKET DEMAND VISUALIZATION
# ============================================================

section_header("", "Market demand by skill", "")


if filtered_df.empty:

    empty_state(
        "bar-chart",
        "No skills match the selected filters",
        "Try a different demand level or skill category.",
    )

else:

    scored_df = filtered_df.copy()

    if "Use_In_Fit_Score" in scored_df.columns:

        scored_df = scored_df[
            scored_df[
                "Use_In_Fit_Score"
            ].apply(
                is_scored_skill
            )
        ]


    if scored_df.empty:

        empty_state(
            "bar-chart",
            "No scored skills match the selected filters",
            "Try a different demand level or skill category.",
        )

    else:

        # Keep chart readable.
        scored_df = (
            scored_df
            .sort_values(
                "Demand_Percentage",
                ascending=False,
            )
            .head(25)
        )

        # Horizontal chart needs ascending order
        # so largest bar appears at top.
        scored_df = scored_df.sort_values(
            "Demand_Percentage",
            ascending=True,
        )

        chart_height = max(
            430,
            min(
                700,
                len(scored_df) * 25,
            ),
        )

        fig = px.bar(
            scored_df,
            x="Demand_Percentage",
            y="Standardized_Skill",
            color="Skill_Category",
            orientation="h",
            height=chart_height,

            # One accent colour: the roles carry up to ten
            # categories, more than the chart palette can tell
            # apart. The category stays in the hover.
            color_discrete_sequence=[
                CHART["blue"],
            ],

            labels={
                "Demand_Percentage":
                    "Market demand (%)",

                "Standardized_Skill":
                    "Skill",

                "Skill_Category":
                    "Category",
            },
        )

        style_chart(fig)

        fig.update_layout(

            showlegend=False,

            # No title or legend above the bars, so no top gap.
            margin=dict(
                t=8,
            ),

            xaxis=dict(
                ticksuffix="%",
                title=dict(
                    text="Market demand (%)",
                ),
            ),

            # Largest bar at the top, across all categories.
            yaxis=dict(
                title=None,
                categoryorder="total ascending",
            ),
        )

        fig.update_traces(
            hovertemplate=(
                "<b>%{y}</b>"
                "<br>%{fullData.name}"
                "<br>Market demand: %{x:.1f}%"
                "<extra></extra>"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displaylogo": False,
            },
        )

        if len(filtered_df) > 25:

            st.caption(
                "Showing the 25 highest-demand skills "
                "matching your current filters."
            )


# ============================================================
# PERSONAL ANALYSIS DIVIDER
# ============================================================

st.html('<hr class="cl-divider">')


# ============================================================
# CHECK SESSION STATE
# ============================================================

if "cl_state" not in st.session_state:

    empty_state(
        "bar-chart",
        "No personal analysis yet",
        (
            "Go to Resume Analyzer, upload your resume, "
            "and run analysis to unlock personalized "
            "market-fit and skill-gap intelligence."
        ),
    )

else:

    try:

        state = CareerLensState(
            **st.session_state[
                "cl_state"
            ]
        )

    except Exception:

        state = None


    # ========================================================
    # NO ANALYSIS
    # ========================================================

    if (
        state is None
        or state.market_fit is None
        or state.candidate_profile is None
    ):

        empty_state(
            "bar-chart",
            "No personal analysis yet",
            (
                "Run Resume Analyzer first so CareerLens "
                "can compare your resume against market demand."
            ),
        )


    # ========================================================
    # PERSONAL ANALYSIS EXISTS
    # ========================================================

    else:

        market_fit = state.market_fit

        matched_skills = (
            market_fit.matched_skills
            or []
        )

        missing_skills = (
            market_fit.missing_skills
            or []
        )


        # ====================================================
        # SCORE
        # ====================================================

        section_header(
            "",
            (
                f"Market fit for "
                f'<span class="cl-wrap">'
                f"{escape(str(market_fit.target_role))}"
                f"</span>"
            ),
            (
                "Based on skills detected in your resume "
                "and CareerLens role-specific market data."
            ),
        )

        score_display(
            score=market_fit.fit_score,
            tier=market_fit.recommendation_tier,
            description=(
                market_fit.summary_explanation
            ),
            # Same one-decimal precision as the Market fit tile.
            decimals=1,
        )


        # ====================================================
        # SUMMARY METRICS
        # ====================================================

        section_header("", "Analysis summary", "")

        total_role_skills = (
            len(matched_skills)
            + len(missing_skills)
        )

        st.html(card_grid([
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{market_fit.fit_score:.1f}%</div>'
            '<div class="cl-stat-label">Market fit</div>'
            '<div class="cl-small cl-muted">Demand-weighted score</div>'
            '</div>',
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{len(matched_skills)}</div>'
            '<div class="cl-stat-label">Matched skills</div>'
            '<div class="cl-small cl-muted">Skills evidenced in your resume</div>'
            '</div>',
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{len(missing_skills)}</div>'
            '<div class="cl-stat-label">Skill gaps</div>'
            '<div class="cl-small cl-muted">Missing target-role skills</div>'
            '</div>',
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{total_role_skills}</div>'
            '<div class="cl-stat-label">Role skills</div>'
            '<div class="cl-small cl-muted">Skills evaluated</div>'
            '</div>',
        ]))


        # ====================================================
        # MATCHED SKILLS
        # ====================================================

        st.html('<hr class="cl-divider">')

        section_header(
            "",
            "Your strengths for this role",
            (
                "Skills already present in your resume "
                "that match the target-role market profile."
            ),
        )


        if matched_skills:

            sorted_matches = sorted(
                matched_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )

            matched_names = [
                item.skill
                for item in sorted_matches
            ]

            skill_chips(
                matched_names[:20],
                "green",
            )

        else:

            notice(
                "No market-matched skills were identified",
                tone="info",
            )


        # ====================================================
        # TOP PRIORITY GAPS
        # ====================================================

        st.html('<hr class="cl-divider">')

        section_header(
            "",
            "Top skill gaps to work on",
            (
                "Start with missing skills that have the "
                "highest market demand for your target role."
            ),
        )


        priority_gaps = sorted(
            missing_skills,
            key=lambda item:
                item.demand_percentage,
            reverse=True,
        )[:5]


        if priority_gaps:

            gap_cards = []

            for index, gap in enumerate(
                priority_gaps,
                start=1,
            ):

                priority = learning_priority(
                    gap.demand_percentage
                )

                if priority == "High":

                    priority_pill = pill(
                        "High priority",
                        "red",
                    )

                elif priority == "Medium":

                    priority_pill = pill(
                        "Medium priority",
                        "amber",
                    )

                else:

                    priority_pill = pill(
                        "Lower priority",
                        "gray",
                    )

                # One card per gap: rank, name, category,
                # demand and learning priority.
                gap_cards.append(
                    '<div class="cl-card cl-stack">'
                    '<div>'
                    '<div class="cl-row">'
                    f'<div class="cl-card-title cl-wrap">{escape(str(gap.skill))}</div>'
                    f'<span class="cl-q-num">#{index}</span>'
                    '</div>'
                    f'<div class="cl-small cl-muted cl-wrap">{escape(str(gap.category))}</div>'
                    '</div>'
                    '<div>'
                    f'<div class="cl-stat-value">{gap.demand_percentage:.0f}%</div>'
                    '<div class="cl-stat-label">Market demand</div>'
                    '</div>'
                    f'<div>{priority_pill}</div>'
                    '</div>'
                )

            st.html(card_grid(gap_cards))

        else:

            notice(
                "No skill gaps identified",
                tone="success",
            )


        # ====================================================
        # CATEGORY BREAKDOWN
        # ====================================================

        st.html('<hr class="cl-divider">')

        section_header(
            "",
            "Skills by category",
            (
                "See where your profile is strongest "
                "and where the largest gaps remain."
            ),
        )


        category_data = {}


        for skill in matched_skills:

            category = (
                skill.category
                or "Other"
            )

            category_data.setdefault(
                category,
                {
                    "Matched": 0,
                    "Missing": 0,
                },
            )

            category_data[
                category
            ]["Matched"] += 1


        for skill in missing_skills:

            category = (
                skill.category
                or "Other"
            )

            category_data.setdefault(
                category,
                {
                    "Matched": 0,
                    "Missing": 0,
                },
            )

            category_data[
                category
            ]["Missing"] += 1


        if category_data:

            category_rows = []

            for category, counts in category_data.items():

                category_rows.append({
                    "Category":
                        category,

                    "Matched":
                        counts["Matched"],

                    "Missing":
                        counts["Missing"],
                })


            category_df = pd.DataFrame(
                category_rows
            )

            category_df["Total"] = (
                category_df["Matched"]
                + category_df["Missing"]
            )

            category_df = (
                category_df
                .sort_values(
                    "Total",
                    ascending=False,
                )
            )


            fig2 = go.Figure()


            fig2.add_trace(
                go.Bar(
                    name="Matched",

                    x=category_df[
                        "Category"
                    ],

                    y=category_df[
                        "Matched"
                    ],

                    marker_color=CHART["green"],

                    hovertemplate=(
                        "<b>%{x}</b>"
                        "<br>Matched: %{y}"
                        "<extra></extra>"
                    ),
                )
            )


            fig2.add_trace(
                go.Bar(
                    name="Missing",

                    x=category_df[
                        "Category"
                    ],

                    y=category_df[
                        "Missing"
                    ],

                    marker_color=CHART["gray"],

                    hovertemplate=(
                        "<b>%{x}</b>"
                        "<br>Missing: %{y}"
                        "<extra></extra>"
                    ),
                )
            )


            style_chart(fig2)

            fig2.update_layout(

                barmode="stack",

                height=380,

                # Matched first in the legend, as in the stack.
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    x=0,
                    traceorder="normal",
                ),

                yaxis=dict(
                    title=dict(
                        text="Number of skills",
                    ),
                    dtick=1,
                ),

                xaxis=dict(
                    title=None,
                ),
            )


            st.plotly_chart(
                fig2,
                use_container_width=True,
                config={
                    "displaylogo": False,
                },
            )

        else:

            empty_state(
                "bar-chart",
                "No skills to chart",
                "Category totals appear once the analysis finds matched "
                "or missing skills for this role.",
            )


        # ====================================================
        # FULL GAP TABLE
        # ====================================================

        st.html('<hr class="cl-divider">')

        section_header(
            "",
            "Full skill gap analysis",
            (
                "Complete list of missing skills ordered "
                "by market demand."
            ),
        )


        gap_rows = []


        for skill in missing_skills:

            gap_rows.append({

                "Skill":
                    skill.skill,

                "Category":
                    skill.category,

                "Market Demand":
                    float(
                        skill.demand_percentage
                    ),

                "Demand Level":
                    skill.demand_level,

                "Learning Priority":
                    learning_priority(
                        skill.demand_percentage
                    ),

                "Market Relevance":
                    priority_reason(
                        skill.demand_percentage
                    ),
            })


        if gap_rows:

            gap_df = pd.DataFrame(
                gap_rows
            )

            gap_df = (
                gap_df
                .sort_values(
                    "Market Demand",
                    ascending=False,
                )
                .reset_index(
                    drop=True
                )
            )


            st.dataframe(

                gap_df,

                hide_index=True,

                use_container_width=True,

                height=430,

                column_config={

                    "Skill":
                        st.column_config.TextColumn(
                            "Skill",
                            width="medium",
                        ),

                    "Category":
                        st.column_config.TextColumn(
                            "Category",
                            width="medium",
                        ),

                    "Market Demand":
                        st.column_config.ProgressColumn(
                            "Market demand",
                            help=(
                                "Relative market demand "
                                "in the CareerLens dataset."
                            ),
                            format="%.0f%%",
                            min_value=0,
                            max_value=100,
                        ),

                    "Demand Level":
                        # Pixel widths fit the full header text;
                        # "small" cut it to "Demand le".
                        st.column_config.TextColumn(
                            "Demand level",
                            width=130,
                        ),

                    "Learning Priority":
                        st.column_config.TextColumn(
                            "Learning priority",
                            width=140,
                        ),

                    # No fixed width: this column takes the
                    # remaining space, so the table never scrolls
                    # sideways on a desktop screen.
                    "Market Relevance":
                        st.column_config.TextColumn(
                            "Market relevance",
                        ),
                },
            )


        else:

            notice(
                "Your resume currently covers all "
                "scored market skills for this role",
                tone="success",
            )


# ============================================================
# DATA NOTE
# ============================================================

st.html('<hr class="cl-divider">')

with st.expander(
    "About CareerLens market data"
):

    st.markdown(
        """
        **Business Analyst and Data Analyst**

        Market intelligence for these roles is derived from the
        CareerLens Market Skill Master dataset.

        **Additional supported roles**

        Additional roles use project-curated role intelligence
        designed for CareerLens educational demonstration.

        These values should not be represented as live,
        externally validated labour-market statistics.

        **Market Fit**

        Your personal Market Fit score is calculated from the
        skills detected in your resume and the demand weights
        associated with the selected target role. The percentage
        is not an arbitrary score generated by the LLM.
        """
    )