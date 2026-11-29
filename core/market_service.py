"""
CareerLens AI - Market Intelligence Service
Deterministic market fit calculations using the Excel dataset.
This is preserved from the original app and significantly expanded.
"""
from __future__ import annotations
import os
import re
import pandas as pd
from functools import lru_cache
from typing import Optional

from core.models import (
    SkillMarketData,
    MarketFitResult,
    CandidateProfile,
    SkillGapItem,
)

# ─────────────────────────────────────────────
# EXCEL PATH
# ─────────────────────────────────────────────
_EXCEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "CareerLens_Market_Skill_Master.xlsx"
)


@lru_cache(maxsize=1)
def load_market_data() -> pd.DataFrame:
    """Load and cache the master market skill dataset."""
    try:
        df = pd.read_excel(_EXCEL_PATH, sheet_name="Market_Skill_Master")
        df["Standardized_Skill"] = df["Standardized_Skill"].astype(str).str.strip()
        df["Role"] = df["Role"].astype(str).str.strip()
        df["Demand_Percentage"] = pd.to_numeric(df["Demand_Percentage"], errors="coerce").fillna(0)
        df["Demand_Level"] = df["Demand_Level"].astype(str).str.strip()
        df["Skill_Category"] = df["Skill_Category"].astype(str).str.strip()
        df["Use_In_Fit_Score"] = df["Use_In_Fit_Score"].astype(str).str.lower().str.strip()
        return df
    except Exception as e:
        print("MARKET DATA LOAD ERROR:", repr(e))
        # Return empty dataframe with correct schema
        return pd.DataFrame(columns=[
            "Role", "Standardized_Skill", "Skill_Category",
            "JD_Frequency", "Demand_Percentage", "Demand_Level", "Use_In_Fit_Score"
        ])


def get_supported_roles() -> list[str]:
    """Return all roles present in the market dataset."""
    df = load_market_data()
    return sorted(df["Role"].unique().tolist())


def get_all_market_skills() -> list[str]:
    """Return all standardized skills across all roles (for NLP matching)."""
    df = load_market_data()
    return df["Standardized_Skill"].dropna().unique().tolist()


def extract_skills_from_text(resume_text: str, skill_list: Optional[list[str]] = None) -> list[str]:
    """
    Deterministic skill extraction using word-boundary regex matching.
    Preserved from original app. Used as baseline for NLP layer.
    """
    if skill_list is None:
        skill_list = get_all_market_skills()

    resume_lower = resume_text.lower()
    found = []

    for skill in skill_list:
        skill_text = str(skill).strip()
        pattern = r'(?<!\w)' + re.escape(skill_text.lower()) + r'(?!\w)'
        if re.search(pattern, resume_lower):
            found.append(skill_text)

    return sorted(set(found))


def calculate_market_fit(
    candidate_skills: list[str],
    target_role: str,
) -> MarketFitResult:
    """
    Deterministic weighted fit score calculation.
    Score = sum(matched skill demand %) / sum(all role skill demand %)
    Original logic from app.py, refactored into a reusable service.
    """
    df = load_market_data()

    role_market = df[
        (df["Role"] == target_role) &
        (df["Use_In_Fit_Score"] == "yes")
    ].copy()

    if role_market.empty:
        return MarketFitResult(
            target_role=target_role,
            fit_score=0.0,
            recommendation_tier="Developing Fit",
            summary_explanation=f"No market data found for '{target_role}'.",
        )

    # Normalize for matching
    candidate_set = {s.lower().strip() for s in candidate_skills}
    role_market["Candidate_Has_Skill"] = role_market["Standardized_Skill"].apply(
        lambda s: s.lower().strip() in candidate_set
    )

    total_weight = role_market["Demand_Percentage"].sum()
    matched_weight = role_market.loc[
        role_market["Candidate_Has_Skill"], "Demand_Percentage"
    ].sum()

    fit_score = round(matched_weight / total_weight * 100, 2) if total_weight > 0 else 0.0

    # Build skill data lists
    matched_skills = []
    missing_skills = []

    for i, (_, row) in enumerate(
        role_market.sort_values("Demand_Percentage", ascending=False).iterrows()
    ):
        item = SkillMarketData(
            skill=row["Standardized_Skill"],
            category=row["Skill_Category"],
            demand_percentage=float(row["Demand_Percentage"]),
            demand_level=row["Demand_Level"],
            is_matched=bool(row["Candidate_Has_Skill"]),
            priority=i + 1,
        )
        if row["Candidate_Has_Skill"]:
            matched_skills.append(item)
        else:
            missing_skills.append(item)

    priority_gaps = missing_skills[:5]

    # Recommendation tier
    if fit_score >= 70:
        tier = "Strong Fit"
    elif fit_score >= 50:
        tier = "Good Potential"
    else:
        tier = "Developing Fit"

    return MarketFitResult(
        target_role=target_role,
        fit_score=fit_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        priority_gaps=priority_gaps,
        total_role_skills=len(role_market),
        matched_count=len(matched_skills),
        missing_count=len(missing_skills),
        recommendation_tier=tier,
        summary_explanation=(
            f"Your profile matches {len(matched_skills)} of {len(role_market)} "
            f"scored skills for {target_role}, giving a weighted fit score of "
            f"{fit_score}%. The score is based on the CareerLens market dataset "
            f"(demand-weighted, not an arbitrary LLM score)."
        ),
    )


def build_skill_gaps(market_fit: MarketFitResult) -> list[SkillGapItem]:
    """Convert missing skills from market fit into SkillGapItem objects."""
    gaps = []
    for i, skill_data in enumerate(market_fit.missing_skills):
        gap = SkillGapItem(
            skill=skill_data.skill,
            priority=i + 1,
            demand_percentage=skill_data.demand_percentage,
            why_it_matters=f"Required in {skill_data.demand_percentage}% of {market_fit.target_role} job postings.",
            market_relevance=skill_data.demand_level,
        )
        gaps.append(gap)
    return gaps


def get_role_market_df(target_role: str) -> pd.DataFrame:
    """Return raw market DataFrame filtered to a role (for charts, etc.)."""
    df = load_market_data()
    return df[df["Role"] == target_role].copy()
