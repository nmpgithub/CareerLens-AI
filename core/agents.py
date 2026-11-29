"""
CareerLens AI - LangGraph Multi-Agent Orchestration System

Implements a genuine stateful multi-agent workflow using LangGraph.

Agents:
1. Coordinator (router/supervisor)
2. Resume Intelligence Agent
3. Market Intelligence Agent
4. JD Match Agent
5. Resume Optimization Agent
6. Career Roadmap Agent
7. Interview Coach Agent
8. Verification Agent
"""
from __future__ import annotations
import json
import time
from datetime import datetime
from typing import Literal, Any

from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

from core.models import (
    CareerLensState,
    CandidateProfile,
    EducationEntry,
    ExperienceEntry,
    ProjectEntry,
    CertificationEntry,
    MarketFitResult,
    JDAnalysis,
    JDMatchResult,
    ResumeVersion,
    CareerRoadmap,
    InterviewPreparation,
    InterviewQuestion,
    VerificationResult,
    AgentExecution,
    RoadmapSkillPlan,
    SkillGapItem,
    OptimizedBullet,
)
from core.resume_parser import parse_resume
from core.market_service import (
    calculate_market_fit,
    extract_skills_from_text,
    get_all_market_skills,
    build_skill_gaps,
    load_market_data,
)
from core.jd_service import extract_jd_requirements, calculate_jd_match
from core.verification_service import verify_resume_content, verify_market_scores, verify_jd_match
from core.llm_config import llm_invoke, is_llm_available
from core.extended_roles import ROLE_EMPHASIS, DEFAULT_EMPHASIS, SUPPORTED_ROLES


# ─────────────────────────────────────────────
# UTILITY
# ─────────────────────────────────────────────
def _log(state: CareerLensState, agent: str, intent: str, action: str,
         tool: str = "", source: str = "", status: str = "completed",
         details: str = "") -> CareerLensState:
    """Add an execution log entry to state."""
    execution = AgentExecution(
        timestamp=datetime.now().strftime("%H:%M:%S"),
        agent=agent,
        intent=intent,
        tool_used=tool,
        data_source=source,
        action=action,
        status=status,
        details=details,
    )
    state.agent_executions.append(execution)
    return state


def _llm_safe(prompt: str, system: str = "", fallback: str = "") -> str:
    """Call LLM and return fallback if unavailable."""
    if not is_llm_available():
        return fallback
    result = llm_invoke(prompt, system)
    if result.startswith("[LLM Error"):
        return fallback
    return result


# ─────────────────────────────────────────────
# COORDINATOR NODE — Router/Supervisor
# ─────────────────────────────────────────────
def coordinator_node(state: CareerLensState) -> CareerLensState:
    """
    Coordinator Agent: understands intent and routes to appropriate agent.
    Uses LLM for intent classification when available, deterministic fallback.
    """
    intent = state.intent
    query = state.user_query.lower() if state.user_query else ""

    state = _log(
        state,
        agent="Coordinator Agent",
        intent=intent,
        action=f"Routing intent '{intent}' to appropriate specialist agent",
        tool="intent_router",
        source="user_input",
    )

    # Determine routing
    if intent == "analyze_resume":
        state.next_agent = "resume_intelligence"
    elif intent == "analyze_market_fit":
        state.next_agent = "market_intelligence"
    elif intent == "analyze_jd":
        state.next_agent = "jd_match"
    elif intent == "optimize_resume":
        state.next_agent = "resume_optimization"
    elif intent == "generate_resume":
        state.next_agent = "resume_intelligence"
    elif intent == "create_roadmap":
        state.next_agent = "career_roadmap"
    elif intent == "prepare_interview":
        state.next_agent = "interview_coach"
    elif intent == "general_career_query":
        # Route based on query content
        if any(kw in query for kw in ["fit", "score", "market", "gap", "skill"]):
            state.next_agent = "market_intelligence"
        elif any(kw in query for kw in ["jd", "job description", "match"]):
            state.next_agent = "jd_match"
        elif any(kw in query for kw in ["resume", "cv", "bullet", "summary"]):
            state.next_agent = "resume_optimization"
        elif any(kw in query for kw in ["interview", "question", "prepare"]):
            state.next_agent = "interview_coach"
        elif any(kw in query for kw in ["roadmap", "plan", "learn", "develop"]):
            state.next_agent = "career_roadmap"
        else:
            state.next_agent = "market_intelligence"
    else:
        state.next_agent = "market_intelligence"

    return state


def _route_from_coordinator(state: CareerLensState) -> str:
    """LangGraph conditional edge: returns next node name."""
    return state.next_agent


def _route_after_resume_intelligence(state: CareerLensState) -> str:
    """Route parsed resumes to the correct next specialist."""
    if state.intent in ("generate_resume", "optimize_resume"):
        return "resume_optimization"
    return "market_intelligence"


# ─────────────────────────────────────────────
# AGENT 1 — Resume Intelligence Agent
# ─────────────────────────────────────────────
def resume_intelligence_node(state: CareerLensState) -> CareerLensState:
    """
    Resume Intelligence Agent.

    Hybrid extraction architecture:
    1. Deterministic NLP parser provides a reliable baseline.
    2. Gemini performs structured semantic extraction.
    3. AI output is converted into CandidateProfile.
    4. Skills are normalized and deduplicated.
    5. Raw source text is retained for verification.

    The LLM is explicitly prohibited from inventing candidate facts.
    """

    state = _log(
        state,
        agent="Resume Intelligence Agent",
        intent="parse_resume",
        action="Parsing resume using deterministic NLP + Gemini structured extraction",
        tool="parse_resume + llm_structured_extraction",
        source="uploaded_resume",
        status="running",
    )

    if not state.resume_text or not state.resume_text.strip():
        state.error = "No resume text provided."
        state.agent_executions[-1].status = "failed"
        state.agent_executions[-1].details = "Resume text is empty."
        return state

    # -------------------------------------------------
    # 1. DETERMINISTIC BASELINE
    # -------------------------------------------------
    extra_skills = get_all_market_skills()

    baseline_profile = parse_resume(
        state.resume_text,
        extra_skills=extra_skills,
    )

    profile = baseline_profile

    # -------------------------------------------------
    # 2. LLM STRUCTURED EXTRACTION
    # -------------------------------------------------
    if is_llm_available():

        extraction_prompt = f"""
You are the Resume Intelligence Agent inside CareerLens AI.

Your task is to extract structured candidate information from the resume
provided below.

CRITICAL RULES:

1. Extract ONLY information explicitly supported by the resume.
2. NEVER invent employers, jobs, degrees, universities, projects,
   certifications, dates, skills, achievements, locations or metrics.
3. If information cannot be confidently identified, use an empty string
   or empty list.
4. Keep separate employers as separate experience entries.
5. Keep separate degrees as separate education entries.
6. Do not place one employer inside another employer's bullet points.
7. Do not place education information inside experience.
8. Do not place skills/interests inside certifications.
9. Preserve numerical metrics exactly as written in the resume.
10. Repair obvious PDF text-spacing artifacts only when meaning is clear.
    Example: "inefficienci es" may become "inefficiencies".
11. Do not rewrite or improve experience yet. This stage is extraction only.
12. Do not infer a location from random text fragments.
13. Deduplicate skills case-insensitively.

Return ONLY valid JSON.

Use EXACTLY this schema:

{{
  "name": "",
  "email": "",
  "phone": "",
  "location": "",
  "linkedin": "",
  "github": "",
  "summary": "",

  "education": [
    {{
      "degree": "",
      "field": "",
      "institution": "",
      "year": "",
      "gpa": ""
    }}
  ],

  "experience": [
    {{
      "title": "",
      "company": "",
      "start": "",
      "end": "",
      "is_internship": false,
      "bullets": [],
      "technologies": []
    }}
  ],

  "projects": [
    {{
      "name": "",
      "description": "",
      "technologies": [],
      "outcome": "",
      "metric": ""
    }}
  ],

  "certifications": [
    {{
      "name": "",
      "issuer": "",
      "year": ""
    }}
  ],

  "technical_skills": [],
  "business_skills": [],
  "soft_skills": [],
  "tools": [],
  "leadership": [],
  "domains": []
}}

RESUME TEXT:

---------------- BEGIN RESUME ----------------

{state.resume_text[:14000]}

---------------- END RESUME ----------------
"""

        llm_result = _llm_safe(
            prompt=extraction_prompt,
            system=(
                "You are a precise resume information extraction engine. "
                "Return only valid JSON grounded in the supplied resume. "
                "Never fabricate candidate information."
            ),
            fallback="",
        )
        # 3. PARSE LLM JSON
        # -------------------------------------------------
        if llm_result and "{" in llm_result:

            try:
                import re

                json_match = re.search(
                    r"\{.*\}",
                    llm_result,
                    re.DOTALL,
                )

                if json_match:

                    extracted = json.loads(
                        json_match.group()
                    )

                    # -----------------------------------------
                    # EDUCATION
                    # -----------------------------------------
                    education_entries = []

                    for item in extracted.get("education", []):
                        if not isinstance(item, dict):
                            continue

                        education_entries.append(
                            EducationEntry(
                                degree=str(item.get("degree", "")).strip(),
                                field=str(item.get("field", "")).strip(),
                                institution=str(
                                    item.get("institution", "")
                                ).strip(),
                                year=str(item.get("year", "")).strip(),
                                gpa=str(item.get("gpa", "")).strip(),
                            )
                        )

                    # -----------------------------------------
                    # EXPERIENCE
                    # -----------------------------------------
                    experience_entries = []

                    for item in extracted.get("experience", []):
                        if not isinstance(item, dict):
                            continue

                        bullets = item.get("bullets", [])

                        if not isinstance(bullets, list):
                            bullets = []

                        technologies = item.get(
                            "technologies",
                            [],
                        )

                        if not isinstance(technologies, list):
                            technologies = []

                        company = str(
                            item.get("company", "")
                        ).strip()

                        title = str(
                            item.get("title", "")
                        ).strip()

                        # Don't create empty fake entries
                        if not company and not title:
                            continue

                        experience_entries.append(
                            ExperienceEntry(
                                title=title,
                                company=company,
                                start=str(
                                    item.get("start", "")
                                ).strip(),
                                end=str(
                                    item.get("end", "")
                                ).strip(),
                                is_internship=bool(
                                    item.get(
                                        "is_internship",
                                        False,
                                    )
                                ),
                                bullets=[
                                    str(b).strip()
                                    for b in bullets
                                    if str(b).strip()
                                ][:8],
                                technologies=[
                                    str(t).strip()
                                    for t in technologies
                                    if str(t).strip()
                                ],
                            )
                        )

                    # -----------------------------------------
                    # PROJECTS
                    # -----------------------------------------
                    project_entries = []

                    for item in extracted.get("projects", []):
                        if not isinstance(item, dict):
                            continue

                        name = str(
                            item.get("name", "")
                        ).strip()

                        if not name:
                            continue

                        technologies = item.get(
                            "technologies",
                            [],
                        )

                        if not isinstance(technologies, list):
                            technologies = []

                        project_entries.append(
                            ProjectEntry(
                                name=name,
                                description=str(
                                    item.get(
                                        "description",
                                        "",
                                    )
                                ).strip(),
                                technologies=[
                                    str(t).strip()
                                    for t in technologies
                                    if str(t).strip()
                                ],
                                outcome=str(
                                    item.get("outcome", "")
                                ).strip(),
                                metric=str(
                                    item.get("metric", "")
                                ).strip(),
                            )
                        )

                    # -----------------------------------------
                    # CERTIFICATIONS
                    # -----------------------------------------
                    certification_entries = []

                    for item in extracted.get(
                        "certifications",
                        [],
                    ):
                        if not isinstance(item, dict):
                            continue

                        cert_name = str(
                            item.get("name", "")
                        ).strip()

                        if not cert_name:
                            continue

                        certification_entries.append(
                            CertificationEntry(
                                name=cert_name,
                                issuer=str(
                                    item.get("issuer", "")
                                ).strip(),
                                year=str(
                                    item.get("year", "")
                                ).strip(),
                            )
                        )

                    # -----------------------------------------
                    # SKILL NORMALIZATION
                    # -----------------------------------------
                    def clean_skill_list(values):
                        if not isinstance(values, list):
                            return []

                        cleaned = []
                        seen = set()

                        preferred = {
                            "sql": "SQL",
                            "python": "Python",
                            "excel": "Excel",
                            "power bi": "Power BI",
                            "tableau": "Tableau",
                            "jira": "Jira",
                            "uat": "UAT",
                            "aws": "AWS",
                            "gcp": "GCP",
                            "azure": "Azure",
                            "dax": "DAX",
                            "pandas": "Pandas",
                            "numpy": "NumPy",
                            "business analysis": "Business Analysis",
                            "requirements gathering": "Requirements Gathering",
                            "project management": "Project Management",
                            "stakeholder management": "Stakeholder Management",
                            "data analysis": "Data Analysis",
                            "data visualization": "Data Visualization",
                            "data validation": "Data Validation",
                            "process mapping": "Process Mapping",
                            "process improvement": "Process Improvement",
                            "communication": "Communication",
                            "collaboration": "Collaboration",
                            "leadership": "Leadership",
                            "reporting": "Reporting",
                        }

                        for value in values:
                            skill = str(value).strip()

                            if not skill:
                                continue

                            key = skill.lower()

                            if key in seen:
                                continue

                            seen.add(key)

                            cleaned.append(
                                preferred.get(
                                    key,
                                    skill,
                                )
                            )

                        return cleaned

                    technical_skills = clean_skill_list(
                        extracted.get(
                            "technical_skills",
                            [],
                        )
                    )

                    business_skills = clean_skill_list(
                        extracted.get(
                            "business_skills",
                            [],
                        )
                    )

                    soft_skills = clean_skill_list(
                        extracted.get(
                            "soft_skills",
                            [],
                        )
                    )

                    tools = clean_skill_list(
                        extracted.get(
                            "tools",
                            [],
                        )
                    )

                    # Combine without duplicates
                    all_skills = []
                    all_seen = set()

                    for skill in (
                        technical_skills
                        + business_skills
                        + soft_skills
                        + tools
                    ):
                        key = skill.lower()

                        if key not in all_seen:
                            all_seen.add(key)
                            all_skills.append(skill)

                    # Keep deterministic skills that AI may miss,
                    # but don't duplicate.
                    for skill in baseline_profile.all_skills:
                        key = skill.strip().lower()

                        if key and key not in all_seen:
                            all_seen.add(key)
                            all_skills.append(skill)

                    # -----------------------------------------
                    # EXPERIENCE DURATION
                    # -----------------------------------------
                    month_numbers = {
                        "jan": 1,
                        "january": 1,
                        "feb": 2,
                        "february": 2,
                        "mar": 3,
                        "march": 3,
                        "apr": 4,
                        "april": 4,
                        "may": 5,
                        "jun": 6,
                        "june": 6,
                        "jul": 7,
                        "july": 7,
                        "aug": 8,
                        "august": 8,
                        "sep": 9,
                        "sept": 9,
                        "september": 9,
                        "oct": 10,
                        "october": 10,
                        "nov": 11,
                        "november": 11,
                        "dec": 12,
                        "december": 12,
                    }

                    def parse_date(value):
                        value = str(value or "").strip().lower()

                        if not value:
                            return None

                        if value in {
                            "present",
                            "current",
                            "ongoing",
                        }:
                            return (2026, 11)

                        year_match = re.search(
                            r"(19\d{2}|20\d{2})",
                            value,
                        )

                        if not year_match:
                            return None

                        year = int(
                            year_match.group()
                        )

                        month = 1

                        for month_name, month_no in (
                            month_numbers.items()
                        ):
                            if month_name in value:
                                month = month_no
                                break

                        return year, month

                    total_months = 0

                    for exp in experience_entries:
                        start_date = parse_date(exp.start)
                        end_date = parse_date(exp.end)

                        if start_date and end_date:

                            months = (
                                (
                                    end_date[0]
                                    - start_date[0]
                                )
                                * 12
                                + (
                                    end_date[1]
                                    - start_date[1]
                                )
                                + 1
                            )

                            if 0 < months <= 600:
                                total_months += months

                    years_experience = round(
                        total_months / 12,
                        1,
                    )

                    # -----------------------------------------
                    # LOCATION SANITY
                    # -----------------------------------------
                    location = str(
                        extracted.get(
                            "location",
                            "",
                        )
                    ).strip()

                    # Reject obvious PDF fragments
                    if re.fullmatch(
                        r"[A-Za-z]{1,3},\s*[A-Za-z]{1,3}",
                        location,
                    ):
                        location = ""

                    # -----------------------------------------
                    # CREATE FINAL PROFILE
                    # -----------------------------------------
                    profile = CandidateProfile(
                        name=(
                            str(
                                extracted.get(
                                    "name",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.name
                        ),
                        email=(
                            str(
                                extracted.get(
                                    "email",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.email
                        ),
                        phone=(
                            str(
                                extracted.get(
                                    "phone",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.phone
                        ),
                        location=(
                            location
                            or baseline_profile.location
                        ),
                        linkedin=(
                            str(
                                extracted.get(
                                    "linkedin",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.linkedin
                        ),
                        github=(
                            str(
                                extracted.get(
                                    "github",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.github
                        ),
                        summary=(
                            str(
                                extracted.get(
                                    "summary",
                                    "",
                                )
                            ).strip()
                            or baseline_profile.summary
                        ),

                        education=(
                            education_entries
                            or baseline_profile.education
                        ),

                        experience=(
                            experience_entries
                            or baseline_profile.experience
                        ),

                        projects=(
                            project_entries
                            or baseline_profile.projects
                        ),

                        certifications=(
                            certification_entries
                            or baseline_profile.certifications
                        ),

                        technical_skills=technical_skills,
                        business_skills=business_skills,
                        soft_skills=soft_skills,
                        tools=tools,
                        all_skills=all_skills,

                        achievements=baseline_profile.achievements,

                        leadership=[
                            str(x).strip()
                            for x in extracted.get(
                                "leadership",
                                [],
                            )
                            if str(x).strip()
                        ],

                        domains=[
                            str(x).strip()
                            for x in extracted.get(
                                "domains",
                                [],
                            )
                            if str(x).strip()
                        ],

                        years_of_experience=(
                            years_experience
                            if years_experience > 0
                            else baseline_profile.years_of_experience
                        ),

                        is_student=baseline_profile.is_student,

                        raw_text=state.resume_text,

                        extraction_confidence=0.92,
                    )

            except Exception as exc:
                print("CAREERLENS LLM EXTRACTION ERROR:", repr(exc))
                # Never break resume analysis just because
                # LLM structured parsing failed.
                profile = baseline_profile

                state.agent_executions[-1].details = (
                    "LLM structured extraction failed; "
                    f"deterministic NLP fallback used. "
                    f"Reason: {str(exc)[:120]}"
                )

    # -------------------------------------------------
    # 4. SAVE FINAL PROFILE
    # -------------------------------------------------
    state.candidate_profile = profile

    state.agent_executions[-1].status = "completed"

    state.agent_executions[-1].details = (
        f"Hybrid NLP + AI extraction completed | "
        f"name='{profile.name}' | "
        f"skills={len(profile.all_skills)} | "
        f"experience={len(profile.experience)} entries | "
        f"projects={len(profile.projects)} entries | "
        f"education={len(profile.education)} entries | "
        f"certifications={len(profile.certifications)} entries | "
        f"confidence={profile.extraction_confidence:.0%}"
    )

    return state

    # Deterministic parsing
    extra_skills = get_all_market_skills()
    profile = parse_resume(state.resume_text, extra_skills=extra_skills)

    # LLM enrichment for summary if missing
    if not profile.summary and is_llm_available():
        llm_summary = _llm_safe(
            prompt=(
                f"Extract the professional summary or objective from this resume:\n\n"
                f"{state.resume_text[:2000]}\n\n"
                "Return ONLY the summary text, 2-4 sentences. If none exists, return empty string."
            ),
            fallback="",
        )
        if llm_summary and not llm_summary.startswith("[LLM"):
            profile.summary = llm_summary.strip()

    state.candidate_profile = profile

    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"Extracted: name='{profile.name}', "
        f"skills={len(profile.all_skills)}, "
        f"experience={len(profile.experience)} entries, "
        f"projects={len(profile.projects)} entries, "
        f"education={len(profile.education)} entries"
    )

    return state


# ─────────────────────────────────────────────
# AGENT 2 — Market Intelligence Agent
# ─────────────────────────────────────────────
def market_intelligence_node(state: CareerLensState) -> CareerLensState:
    """
    Market Intelligence Agent.
    Calculates deterministic market fit score using the Excel dataset.
    LLM explains the score — it does NOT generate the score.
    """
    state = _log(
        state,
        agent="Market Intelligence Agent",
        intent="analyze_market_fit",
        action=f"Calculating market fit for '{state.target_role}'",
        tool="calculate_market_fit + load_market_skills",
        source="CareerLens_Market_Skill_Master.xlsx",
        status="running",
    )

    # Ensure we have a candidate profile
    if state.candidate_profile is None:
        if state.resume_text:
            profile = parse_resume(state.resume_text, extra_skills=get_all_market_skills())
            state.candidate_profile = profile
        else:
            state.error = "No candidate profile available for market analysis."
            state.agent_executions[-1].status = "failed"
            return state

    candidate_skills = state.candidate_profile.all_skills

    # Additional skills from text (catches multi-word skills)
    if state.resume_text:
        extra = extract_skills_from_text(state.resume_text, get_all_market_skills())
        candidate_skills = list(set(candidate_skills + extra))

    # Deterministic market fit calculation
    market_fit = calculate_market_fit(candidate_skills, state.target_role)

    # LLM explanation of the score
    if is_llm_available():
        matched_names = [s.skill for s in market_fit.matched_skills[:5]]
        gap_names = [s.skill for s in market_fit.priority_gaps[:5]]
        llm_explanation = _llm_safe(
            prompt=(
                f"A candidate has a {market_fit.fit_score}% market fit score for {state.target_role}.\n"
                f"Matched skills: {matched_names}\n"
                f"Priority gaps: {gap_names}\n"
                f"The score is {market_fit.recommendation_tier}.\n\n"
                "In 3-4 professional sentences, explain what this score means for the candidate's "
                "readiness for this role and what their most impactful next steps would be. "
                "Be specific to these exact skills."
            ),
            fallback=market_fit.summary_explanation,
        )
        if llm_explanation and not llm_explanation.startswith("[LLM"):
            market_fit.summary_explanation = llm_explanation

    # Build skill gaps
    skill_gaps = build_skill_gaps(market_fit)
    state.market_fit = market_fit
    state.skill_gaps = skill_gaps

    # Verification: confirm score came from dataset
    verification = verify_market_scores(market_fit, state.target_role)
    state.verification = verification

    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"Fit score: {market_fit.fit_score}% | "
        f"Matched: {market_fit.matched_count} | "
        f"Missing: {market_fit.missing_count} | "
        f"Tier: {market_fit.recommendation_tier}"
    )
    state.agent_executions[-1].verification_status = verification.status

    return state


# ─────────────────────────────────────────────
# AGENT 3 — JD Match Agent
# ─────────────────────────────────────────────
def jd_match_node(state: CareerLensState) -> CareerLensState:
    """
    JD Match Agent.
    Extracts JD requirements and calculates transparent weighted match score.
    """
    state = _log(
        state,
        agent="JD Match Agent",
        intent="analyze_jd",
        action="Extracting JD requirements and calculating match score",
        tool="extract_jd_requirements + calculate_jd_match",
        source="user_provided_JD",
        status="running",
    )

    if not state.jd_text or not state.jd_text.strip():
        state.error = "No job description provided."
        state.agent_executions[-1].status = "failed"
        return state

    # Ensure candidate profile
    if state.candidate_profile is None:
        if state.resume_text:
            state.candidate_profile = parse_resume(
                state.resume_text, extra_skills=get_all_market_skills()
            )
        else:
            state.error = "No candidate profile for JD matching."
            state.agent_executions[-1].status = "failed"
            return state

    # Deterministic JD extraction
    jd_analysis = extract_jd_requirements(state.jd_text)

    # LLM enrichment: extract additional domain-specific requirements
    if is_llm_available():
        llm_jd_extra = _llm_safe(
            prompt=(
                f"From this job description, extract:\n"
                f"1. 3-5 key responsibilities (brief phrases)\n"
                f"2. Any domain/industry requirements\n"
                f"3. Any seniority indicators\n\n"
                f"JD: {state.jd_text[:2000]}\n\n"
                f"Return as JSON: {{\"responsibilities\": [...], \"domain\": [...], \"seniority\": \"...\"}}"
            ),
            fallback="",
        )
        if llm_jd_extra and "{" in llm_jd_extra:
            try:
                # Extract JSON
                import re
                json_match = re.search(r'\{.*\}', llm_jd_extra, re.DOTALL)
                if json_match:
                    extra = json.loads(json_match.group())
                    if extra.get("responsibilities"):
                        jd_analysis.responsibilities = (
                            jd_analysis.responsibilities + extra["responsibilities"]
                        )[:10]
                    if extra.get("domain"):
                        jd_analysis.domain_requirements = extra["domain"]
                    if extra.get("seniority"):
                        jd_analysis.seniority_level = extra["seniority"]
            except Exception:
                pass

    # Deterministic match calculation
    jd_match = calculate_jd_match(state.candidate_profile, jd_analysis)

    # LLM narrative explanation
    if is_llm_available():
        llm_narrative = _llm_safe(
            prompt=(
                f"A candidate has a {jd_match.match_score}% JD match score.\n"
                f"Matched: {jd_match.matched_requirements[:5]}\n"
                f"Missing: {jd_match.missing_requirements[:5]}\n\n"
                "In 3-5 professional sentences, explain what this score means and "
                "provide the top 3 most actionable improvements the candidate should make to their resume."
            ),
            fallback=jd_match.score_explanation,
        )
        if llm_narrative and not llm_narrative.startswith("[LLM"):
            jd_match.score_explanation = llm_narrative

    state.jd_analysis = jd_analysis
    state.jd_match = jd_match

    # JD verification
    verification = verify_jd_match(jd_match, jd_analysis, state.candidate_profile)
    state.verification = verification

    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"JD match: {jd_match.match_score}% | "
        f"Required matched: {len(jd_match.matched_requirements)} | "
        f"Missing: {len(jd_match.missing_requirements)}"
    )
    state.agent_executions[-1].verification_status = verification.status

    return state


# ─────────────────────────────────────────────
# AGENT 4 — Resume Optimization Agent
# ─────────────────────────────────────────────
def resume_optimization_node(state: CareerLensState) -> CareerLensState:
    """
    Resume Optimization Agent.
    Creates role/JD-targeted resume content using genuine candidate data.
    NEVER fabricates facts.
    """
    state = _log(
        state,
        agent="Resume Optimization Agent",
        intent="optimize_resume",
        action=f"Generating role-targeted resume for '{state.target_role}' using '{state.selected_template}' template",
        tool="optimize_resume_content",
        source="candidate_profile + market_intelligence",
        status="running",
    )

    if state.candidate_profile is None:
        state.error = "No candidate profile for resume optimization."
        state.agent_executions[-1].status = "failed"
        return state

    profile = state.candidate_profile
    role = state.target_role
    template = state.selected_template
    role_config = ROLE_EMPHASIS.get(role, DEFAULT_EMPHASIS)

    # Prioritize skills for this role
    role_key_skills = role_config.get("key_skills", [])
    candidate_skill_set = {s.lower().strip() for s in profile.all_skills}

    # Skills the candidate HAS that are valuable for this role (in priority order)
    prioritized_skills = []
    for skill in role_key_skills:
        if skill.lower().strip() in candidate_skill_set:
            prioritized_skills.append(skill)
    # Add remaining candidate skills
    for skill in profile.all_skills:
        if skill not in prioritized_skills:
            prioritized_skills.append(skill)

    # Prioritize projects relevant to the role
    project_names = [p.name for p in profile.projects]

    # Optimize summary using LLM if available, else rule-based
    if is_llm_available() and profile.summary:
        optimized_summary = _llm_safe(
            prompt=(
                f"Rewrite this professional summary to be targeted at a {role} role.\n"
                f"Use ONLY information present in the original. Do NOT add skills or achievements not mentioned.\n"
                f"Original summary: {profile.summary}\n"
                f"Candidate skills: {', '.join(profile.all_skills[:15])}\n"
                f"Target role: {role}\n"
                f"Key skills for this role: {', '.join(role_key_skills[:8])}\n\n"
                "Requirements:\n"
                "- Keep it to 3-4 sentences\n"
                "- Mention only genuine skills from the original\n"
                "- Use strong action-oriented language\n"
                "- Make it role-specific\n"
                "- Do NOT invent any metrics or experiences\n"
                "Return ONLY the rewritten summary."
            ),
            fallback=profile.summary,
        )
    elif profile.summary:
        optimized_summary = profile.summary
    elif profile.all_skills:
        # Build a basic summary from extracted data
        top_skills = ", ".join(profile.all_skills[:4])
        exp_text = f"{profile.years_of_experience} years of experience" if profile.years_of_experience > 0 else ""
        optimized_summary = (
            f"{'Aspiring' if profile.is_student else 'Detail-oriented'} {role} "
            f"{'candidate' if profile.is_student else 'professional'} "
            f"{exp_text + ' ' if exp_text else ''}with skills in {top_skills}. "
            f"Seeking to apply analytical and problem-solving capabilities in a {role} role."
        )
    else:
        optimized_summary = ""

    # Optimize experience bullets using LLM
    optimized_bullets: dict[str, list[str]] = {}
    action_verbs = role_config.get("action_verbs", DEFAULT_EMPHASIS["action_verbs"])

    for exp in profile.experience:
        if not exp.bullets:
            optimized_bullets[exp.company] = []
            continue

        if is_llm_available():
            bullets_text = "\n".join([f"- {b}" for b in exp.bullets])
            llm_bullets = _llm_safe(
                prompt=(
                    f"Improve these resume bullet points for a {role} role.\n"
                    f"Company: {exp.company}, Title: {exp.title}\n\n"
                    f"Original bullets:\n{bullets_text}\n\n"
                    f"Requirements:\n"
                    f"- Do NOT invent any facts, metrics, or achievements not in the originals\n"
                    f"- Improve action verbs (use: {', '.join(action_verbs[:5])})\n"
                    f"- Emphasize aspects relevant to {role}\n"
                    f"- Keep all metrics exactly as they appear in originals\n"
                    f"- Each bullet must start with a past-tense action verb\n"
                    f"- Return ONLY the improved bullets as a JSON array of strings: [\"bullet1\", \"bullet2\", ...]"
                ),
                fallback="",
            )
            if llm_bullets and "[" in llm_bullets:
                try:
                    import re
                    arr_match = re.search(r'\[.*\]', llm_bullets, re.DOTALL)
                    if arr_match:
                        improved = json.loads(arr_match.group())
                        optimized_bullets[exp.company] = [str(b) for b in improved[:6]]
                        continue
                except Exception:
                    pass

        # Fallback: use original bullets
        optimized_bullets[exp.company] = exp.bullets[:6]

    # JD keywords to add
    added_keywords = []
    if state.jd_match and state.jd_analysis:
        missing_ats = state.jd_match.missing_ats_keywords[:5]
        for kw in missing_ats:
            if kw.lower() in candidate_skill_set:
                added_keywords.append(kw)

    # Section order for template
    section_order = role_config.get("section_order", DEFAULT_EMPHASIS["section_order"])
    if template == "Early Career":
        section_order = ["summary", "education", "skills", "projects", "experience", "certifications"]
    elif template == "Executive Minimal":
        section_order = ["experience", "summary", "education", "skills", "projects", "certifications"]

    resume_version = ResumeVersion(
        target_role=role,
        template=template,
        candidate_name=profile.name,
        summary=optimized_summary,
        experience_bullets=optimized_bullets,
        prioritized_skills=prioritized_skills[:20],
        prioritized_projects=project_names,
        section_order=section_order,
        added_keywords=added_keywords,
        generation_notes=(
            f"Resume generated for {role} using {template} template. "
            f"All content is derived from the candidate's source resume. "
            f"No facts have been fabricated."
        ),
    )

    state.resume_version = resume_version

    # Route to verification
    state.next_agent = "verification"

    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"Generated {template} resume for {role} | "
        f"Prioritized {len(prioritized_skills)} skills | "
        f"Optimized {len(optimized_bullets)} experience entries"
    )

    return state


# ─────────────────────────────────────────────
# AGENT 5 — Career Roadmap Agent
# ─────────────────────────────────────────────
def career_roadmap_node(state: CareerLensState) -> CareerLensState:
    """
    Career Roadmap Agent.
    Generates personalized 30/60/90-day roadmap using skill gaps.
    """
    state = _log(
        state,
        agent="Career Roadmap Agent",
        intent="create_roadmap",
        action=f"Building personalized 30/60/90-day career roadmap for {state.target_role}",
        tool="build_career_roadmap",
        source="market_intelligence + candidate_profile",
        status="running",
    )

    # Get skill gaps
    gaps = state.skill_gaps
    if not gaps and state.market_fit:
        gaps = build_skill_gaps(state.market_fit)

    if not gaps:
        state.agent_executions[-1].status = "failed"
        state.agent_executions[-1].details = "No skill gaps identified. Run market analysis first."
        return state

    role = state.target_role

    # Distribute gaps into 30/60/90 day phases
    tier1 = gaps[:3]   # 30-day: highest priority
    tier2 = gaps[3:6]  # 60-day: medium priority
    tier3 = gaps[6:9]  # 90-day: longer-term

    def build_plan(skill_gap: SkillGapItem, timeframe: str) -> RoadmapSkillPlan:
        """Build a roadmap plan for a single skill gap."""
        skill = skill_gap.skill
        demand = skill_gap.demand_percentage

        if is_llm_available():
            llm_plan = _llm_safe(
                prompt=(
                    f"Create a learning plan for '{skill}' as part of a {role} career roadmap.\n"
                    f"Market demand: {demand}%\n"
                    f"Timeframe: {timeframe}\n\n"
                    f"Return JSON with these exact keys:\n"
                    '{"why_it_matters": "...", "learning_objective": "...", '
                    '"suggested_practice": "...", "mini_project": "...", "measurable_outcome": "..."}'
                ),
                fallback="",
            )
            if llm_plan and "{" in llm_plan:
                try:
                    import re
                    json_match = re.search(r'\{.*\}', llm_plan, re.DOTALL)
                    if json_match:
                        d = json.loads(json_match.group())
                        return RoadmapSkillPlan(
                            skill=skill,
                            priority=skill_gap.priority,
                            why_it_matters=d.get("why_it_matters", f"Demanded in {demand}% of {role} roles."),
                            learning_objective=d.get("learning_objective", f"Build foundational {skill} skills."),
                            suggested_practice=d.get("suggested_practice", f"Complete an online {skill} course."),
                            mini_project=d.get("mini_project", f"Build a small project using {skill}."),
                            measurable_outcome=d.get("measurable_outcome", f"Demonstrate {skill} in a portfolio project."),
                            market_relevance=skill_gap.market_relevance,
                            timeframe=timeframe,
                        )
                except Exception:
                    pass

        # Fallback plan
        return RoadmapSkillPlan(
            skill=skill,
            priority=skill_gap.priority,
            why_it_matters=f"Demanded in {demand}% of {role} job postings, making it a critical gap.",
            learning_objective=f"Develop working knowledge and practical experience with {skill}.",
            suggested_practice=f"Complete a structured online course on {skill} (Coursera, LinkedIn Learning, or Udemy).",
            mini_project=f"Build a real-world mini project that demonstrates {skill} in a {role} context.",
            measurable_outcome=f"Add {skill} to your resume backed by a portfolio project or certification.",
            market_relevance=skill_gap.market_relevance,
            timeframe=timeframe,
        )

    plan_30 = [build_plan(g, "30-day") for g in tier1]
    plan_60 = [build_plan(g, "60-day") for g in tier2]
    plan_90 = [build_plan(g, "90-day") for g in tier3]

    # Overall strategy from LLM or rule-based
    if is_llm_available():
        strategy = _llm_safe(
            prompt=(
                f"Write a 3-sentence overall career development strategy for someone targeting {role}, "
                f"focusing first on: {[g.skill for g in tier1]}. "
                f"Be specific, actionable, and encouraging."
            ),
            fallback=(
                f"Focus on closing your most critical skill gaps for {role} in the first 30 days. "
                f"Build practical experience through hands-on projects in the 60-day phase. "
                f"By day 90, you should be able to demonstrate role-relevant skills in interviews and your portfolio."
            ),
        )
    else:
        strategy = (
            f"Focus on closing your most critical skill gaps for {role} in the first 30 days. "
            f"Build practical experience through hands-on projects in the 60-day phase. "
            f"By day 90, you should be able to demonstrate role-relevant skills in interviews and your portfolio."
        )

    roadmap = CareerRoadmap(
        target_role=role,
        plan_30_day=plan_30,
        plan_60_day=plan_60,
        plan_90_day=plan_90,
        overall_strategy=strategy,
        milestone_30=f"Complete foundational learning for {tier1[0].skill if tier1 else 'top skill'}",
        milestone_60=f"Build a portfolio project demonstrating {tier1[0].skill if tier1 else 'key skills'}",
        milestone_90=f"Interview-ready with demonstrable {role} skills",
        daily_1_10=f"Focus: {tier1[0].skill if tier1 else 'skill development'}",
        daily_11_20=f"Focus: {tier1[1].skill if len(tier1) > 1 else 'practice and application'}",
        daily_21_30=f"Focus: {tier1[2].skill if len(tier1) > 2 else 'project building'}",
        daily_31_60=f"Focus: {', '.join([g.skill for g in tier2]) if tier2 else 'intermediate skills'}",
        daily_61_90=f"Focus: {', '.join([g.skill for g in tier3]) if tier3 else 'advanced skills and interview prep'}",
    )

    state.career_roadmap = roadmap
    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"Built 30/60/90-day roadmap | "
        f"30-day: {len(plan_30)} skills | "
        f"60-day: {len(plan_60)} skills | "
        f"90-day: {len(plan_90)} skills"
    )

    return state


# ─────────────────────────────────────────────
# AGENT 6 — Interview Coach Agent
# ─────────────────────────────────────────────
def interview_coach_node(state: CareerLensState) -> CareerLensState:
    """
    Interview Coach Agent.
    Generates personalized interview questions based on candidate profile.
    """
    state = _log(
        state,
        agent="Interview Coach Agent",
        intent="prepare_interview",
        action=f"Generating personalized interview questions for {state.target_role}",
        tool="generate_interview_questions",
        source="candidate_profile + market_intelligence",
        status="running",
    )

    profile = state.candidate_profile
    role = state.target_role

    if profile is None:
        state.agent_executions[-1].status = "failed"
        state.agent_executions[-1].details = "No candidate profile available."
        return state

    questions: list[InterviewQuestion] = []

    # --- Rule-based questions (always generated, no LLM needed) ---
    # HR Questions
    questions.append(InterviewQuestion(
        category="HR",
        question=f"Tell me about yourself and why you're applying for this {role} position.",
        answer_framework=(
            "Structure: Present → Past → Future (2-3 mins). "
            f"Present your current background, relevant {role} skills, "
            "then connect to why this role excites you."
        ),
        tags=["introduction", "hr", "general"],
    ))
    questions.append(InterviewQuestion(
        category="HR",
        question="What are your greatest strengths and how do they apply to this role?",
        answer_framework=(
            f"Select 2-3 genuine strengths relevant to {role} "
            "(e.g., from: " + ", ".join(profile.soft_skills[:3]) + "). "
            "Provide specific examples from your experience."
        ),
        tags=["strengths", "hr"],
    ))
    questions.append(InterviewQuestion(
        category="HR",
        question="Describe a situation where you had to work under pressure to meet a deadline.",
        answer_framework=(
            "Use STAR: Situation → Task → Action → Result. "
            "Pick a genuine example from your experience, emphasize your process."
        ),
        tags=["behavioral", "pressure", "deadlines"],
    ))

    # Technical questions based on matched skills
    if profile.technical_skills:
        for skill in profile.technical_skills[:3]:
            questions.append(InterviewQuestion(
                category="Technical",
                question=f"How have you used {skill} in your previous work or projects? Walk me through a specific example.",
                answer_framework=(
                    f"Describe a specific project/task where you used {skill}. "
                    "Mention the problem, your approach, and the outcome."
                ),
                tags=["technical", skill.lower()],
            ))

    # Project-based questions
    for proj in profile.projects[:2]:
        if proj.name:
            questions.append(InterviewQuestion(
                category="Project",
                question=f"Can you walk me through your '{proj.name}' project? What was your role and what challenges did you face?",
                answer_framework=(
                    "Explain the problem, your contribution, technologies used, "
                    "challenges overcome, and the final outcome/impact."
                ),
                tags=["project", "technical"],
            ))

    # Behavioral
    questions.append(InterviewQuestion(
        category="Behavioral",
        question="Describe a time you had to collaborate with stakeholders who had conflicting priorities. How did you manage it?",
        answer_framework=(
            "STAR format. Focus on communication, listening, finding common ground, "
            "and achieving a mutually acceptable outcome."
        ),
        tags=["behavioral", "stakeholder", "conflict"],
    ))
    questions.append(InterviewQuestion(
        category="Behavioral",
        question="Give an example of a time you used data to influence a business decision.",
        answer_framework=(
            "Describe the data you had, the insight you derived, "
            "how you presented it to decision makers, and the outcome."
        ),
        tags=["behavioral", "data-driven"],
    ))

    # Role-specific scenario questions
    if role == "Business Analyst":
        questions.append(InterviewQuestion(
            category="Scenario",
            question="A stakeholder gives you ambiguous requirements. How do you proceed?",
            answer_framework=(
                "Describe your elicitation process: schedule a requirements workshop, "
                "ask clarifying questions, use use cases/process maps, validate iteratively."
            ),
            tags=["scenario", "requirements", "ba"],
        ))
    elif role == "Data Analyst":
        questions.append(InterviewQuestion(
            category="Scenario",
            question="You notice an anomaly in your data pipeline that is producing incorrect reports. How do you investigate?",
            answer_framework=(
                "Explain your debugging approach: check data sources, validate transformations, "
                "trace the pipeline step-by-step, document findings, fix root cause."
            ),
            tags=["scenario", "data-quality", "da"],
        ))
    elif role == "Product Manager":
        questions.append(InterviewQuestion(
            category="Scenario",
            question="How would you prioritize features in a product roadmap when resources are limited?",
            answer_framework=(
                "Discuss frameworks: MoSCoW, RICE, Kano model. "
                "Explain how you balance business value, user impact, and technical effort."
            ),
            tags=["scenario", "prioritization", "pm"],
        ))

    # Weak-area questions (based on skill gaps)
    if state.skill_gaps:
        top_gap = state.skill_gaps[0]
        questions.append(InterviewQuestion(
            category="Weak-Area",
            question=f"How familiar are you with {top_gap.skill}, and how are you developing this skill?",
            answer_framework=(
                f"Be honest about your current level with {top_gap.skill}. "
                "Describe concrete steps you are taking to develop it "
                "(courses, projects, self-study). Show initiative."
            ),
            tags=["weak-area", top_gap.skill.lower()],
        ))

    # LLM-generated personalized questions
    if is_llm_available():
        llm_questions_text = _llm_safe(
            prompt=(
                f"Generate 5 personalized interview questions for a {role} candidate with these characteristics:\n"
                f"- Technical skills: {', '.join(profile.technical_skills[:5])}\n"
                f"- Business skills: {', '.join(profile.business_skills[:5])}\n"
                f"- Projects: {', '.join([p.name for p in profile.projects[:3]])}\n"
                f"- Experience: {profile.years_of_experience} years\n"
                f"- Key gaps: {', '.join([g.skill for g in state.skill_gaps[:3]])}\n\n"
                "Requirements:\n"
                "- Questions must be specific to this candidate's actual background\n"
                "- Include a mix of technical, behavioral, and role-specific questions\n"
                "- Each question should have a brief answer framework\n"
                "Return as JSON array:\n"
                '[{"category": "...", "question": "...", "answer_framework": "..."}]'
            ),
            fallback="",
        )
        if llm_questions_text and "[" in llm_questions_text:
            try:
                import re
                arr_match = re.search(r'\[.*\]', llm_questions_text, re.DOTALL)
                if arr_match:
                    llm_q_list = json.loads(arr_match.group())
                    for q in llm_q_list[:5]:
                        questions.append(InterviewQuestion(
                            category=q.get("category", "General"),
                            question=q.get("question", ""),
                            answer_framework=q.get("answer_framework", ""),
                            tags=["ai-generated"],
                        ))
            except Exception:
                pass

    prep = InterviewPreparation(
        target_role=role,
        questions=questions,
        preparation_strategy=(
            f"Focus your preparation on demonstrating your {role} analytical skills "
            f"through specific examples from your experience. "
            f"Practice the STAR method for behavioral questions. "
            f"Be prepared to discuss your projects ({', '.join([p.name for p in profile.projects[:2]])}) in depth."
            if profile.projects else
            f"Focus on demonstrating your {role} skills through specific examples. "
            "Practice the STAR method for behavioral questions."
        ),
        focus_areas=[g.skill for g in state.skill_gaps[:3]] + profile.technical_skills[:3],
    )

    state.interview_prep = prep
    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].details = (
        f"Generated {len(questions)} personalized interview questions | "
        f"Categories: {set(q.category for q in questions)}"
    )

    return state


# ─────────────────────────────────────────────
# AGENT 7 — Verification Agent
# ─────────────────────────────────────────────
def verification_node(state: CareerLensState) -> CareerLensState:
    """
    Verification Agent.
    Verifies that optimized resume content is factually grounded.
    """
    state = _log(
        state,
        agent="Verification Agent",
        intent="verify_resume_claims",
        action="Checking resume content against source candidate data",
        tool="verify_resume_claims",
        source="candidate_profile + resume_version",
        status="running",
    )

    if state.resume_version is None or state.candidate_profile is None:
        state.agent_executions[-1].status = "failed"
        state.agent_executions[-1].details = "No resume version to verify."
        return state

    verification = verify_resume_content(state.candidate_profile, state.resume_version)
    state.verification = verification

    state.agent_executions[-1].status = "completed"
    state.agent_executions[-1].verification_status = verification.status
    state.agent_executions[-1].details = (
        f"Verification: {verification.status} | "
        f"Flags: {len(verification.flags)} | "
        f"Verified claims: {len(verification.verified_claims)}"
    )

    # If FAILED, we don't block but surface the flags to the user
    # The UI handles the final decision
    return state


# ─────────────────────────────────────────────
# BUILD THE LANGGRAPH WORKFLOW
# ─────────────────────────────────────────────
def _build_graph():
    """Construct the LangGraph stateful multi-agent workflow."""
    workflow = StateGraph(CareerLensState) # We use dict for compatibility with LangGraph

    # Add nodes
    workflow.add_node("coordinator", coordinator_node)
    workflow.add_node("resume_intelligence", resume_intelligence_node)
    workflow.add_node("market_intelligence", market_intelligence_node)
    workflow.add_node("jd_match", jd_match_node)
    workflow.add_node("resume_optimization", resume_optimization_node)
    workflow.add_node("career_roadmap", career_roadmap_node)
    workflow.add_node("interview_coach", interview_coach_node)
    workflow.add_node("verification", verification_node)

    # Entry point
    workflow.set_entry_point("coordinator")

    # Conditional routing from coordinator
    workflow.add_conditional_edges(
        "coordinator",
        _route_from_coordinator,
        {
            "resume_intelligence": "resume_intelligence",
            "market_intelligence": "market_intelligence",
            "jd_match": "jd_match",
            "resume_optimization": "resume_optimization",
            "career_roadmap": "career_roadmap",
            "interview_coach": "interview_coach",
            "verification": "verification",
        },
    )

    # After resume parsing, continue according to the requested workflow.
    workflow.add_conditional_edges(
        "resume_intelligence",
        _route_after_resume_intelligence,
        {
            "market_intelligence": "market_intelligence",
            "resume_optimization": "resume_optimization",
        },
    )

    # After market analysis → END (or continue if more context)
    workflow.add_edge("market_intelligence", END)

    # After JD match → END
    workflow.add_edge("jd_match", END)

    # After resume optimization → verification
    workflow.add_conditional_edges(
        "resume_optimization",
        _route_from_coordinator,
        {
            "verification": "verification",
        },
    )

    # After verification → END
    workflow.add_edge("verification", END)

    # After roadmap → END
    workflow.add_edge("career_roadmap", END)

    # After interview coach → END
    workflow.add_edge("interview_coach", END)

    return workflow.compile()


# Compile the graph once
_graph = None

def get_graph():
    global _graph
    if _graph is None:
        _graph = _build_graph()
    return _graph


# ─────────────────────────────────────────────
# PUBLIC API — Run Agent Workflow
# ─────────────────────────────────────────────
def run_agent_workflow(
    intent: str,
    target_role: str = "",
    resume_text: str = "",
    jd_text: str = "",
    user_query: str = "",
    selected_template: str = "Classic ATS",
    existing_state: CareerLensState | None = None,
) -> CareerLensState:
    """Main entry point for the CareerLens multi-agent workflow."""
    if existing_state:
        state = existing_state.model_copy(deep=True)
        state.intent = intent or state.intent
        if target_role:
            state.target_role = target_role
        if resume_text:
            state.resume_text = resume_text
        if jd_text:
            state.jd_text = jd_text
        if user_query:
            state.user_query = user_query
        if selected_template:
            state.selected_template = selected_template
        state.error = ""
    else:
        state = CareerLensState(
            intent=intent,
            target_role=target_role,
            resume_text=resume_text,
            jd_text=jd_text,
            user_query=user_query,
            selected_template=selected_template,
        )

    try:
        graph = get_graph()
        result = graph.invoke(state.model_dump())
        return CareerLensState(**result)
    except Exception as exc:
        print("LANGGRAPH FALLBACK:", repr(exc))
        fallback_state = _run_fallback(state, intent)

        success = False
        if intent in ("generate_resume", "optimize_resume"):
            success = fallback_state.resume_version is not None
        elif intent == "analyze_resume":
            success = fallback_state.candidate_profile is not None
        elif intent == "analyze_market_fit":
            success = fallback_state.market_fit is not None
        elif intent == "analyze_jd":
            success = fallback_state.jd_match is not None
        elif intent == "create_roadmap":
            success = fallback_state.career_roadmap is not None
        elif intent == "prepare_interview":
            success = fallback_state.interview_prep is not None

        if success:
            fallback_state.error = ""
        else:
            fallback_state.error = f"Workflow could not complete: {str(exc)[:160]}"
        return fallback_state


def _run_fallback(state: CareerLensState, intent: str) -> CareerLensState:
    """
    Direct fallback execution without LangGraph graph.
    Runs agents sequentially based on intent.
    """
    state = coordinator_node(state)

    next_agent = state.next_agent

    if next_agent == "resume_intelligence":
        state = resume_intelligence_node(state)
        state = market_intelligence_node(state)
    elif next_agent == "market_intelligence":
        if state.candidate_profile is None and state.resume_text:
            state = resume_intelligence_node(state)
        state = market_intelligence_node(state)
    elif next_agent == "jd_match":
        if state.candidate_profile is None and state.resume_text:
            state = resume_intelligence_node(state)
        state = jd_match_node(state)
    elif next_agent == "resume_optimization":
        if state.candidate_profile is None and state.resume_text:
            state = resume_intelligence_node(state)
        state = resume_optimization_node(state)
        state = verification_node(state)
    elif next_agent == "career_roadmap":
        if not state.skill_gaps and state.resume_text:
            state = resume_intelligence_node(state)
            state = market_intelligence_node(state)
        state = career_roadmap_node(state)
    elif next_agent == "interview_coach":
        if state.candidate_profile is None and state.resume_text:
            state = resume_intelligence_node(state)
        if not state.skill_gaps and state.market_fit is None:
            state = market_intelligence_node(state)
        state = interview_coach_node(state)
    else:
        state = market_intelligence_node(state)

    return state

    # ============================================================
# CAREERLENS — PROFESSIONAL CAREER ROADMAP AGENT V2
# Paste this COMPLETE block at the END of core/agents.py
# ============================================================

def career_roadmap_node(state: CareerLensState) -> CareerLensState:
    """
    Career Roadmap Agent V2

    Builds a detailed, role-specific 30/60/90-day development roadmap
    from verified CareerLens skill gaps.

    Market-demand percentages come ONLY from CareerLens market data.
    Gemini is used for contextual learning-plan generation, not for
    inventing market statistics.
    """

    # Local imports keep this upgrade compatible with the existing file.
    from core.models import (
        RoadmapSkillPlan,
        RoadmapAction,
        RoadmapInterviewQuestion,
        RoadmapResource,
        RoadmapPhase,
        CareerRoadmap,
        SkillGapItem,
    )

    import json
    import re


    # --------------------------------------------------------
    # EXECUTION LOG
    # --------------------------------------------------------

    state = _log(
        state,
        agent="Career Roadmap Agent",
        intent="create_roadmap",
        action=(
            f"Building detailed professional 30/60/90-day "
            f"career roadmap for '{state.target_role}'"
        ),
        tool="professional_career_roadmap_v2",
        source="market_intelligence + candidate_profile + skill_gaps",
        status="running",
    )


    # --------------------------------------------------------
    # GET VERIFIED SKILL GAPS
    # --------------------------------------------------------

    gaps = list(
        state.skill_gaps or []
    )

    if not gaps and state.market_fit:

        gaps = build_skill_gaps(
            state.market_fit
        )


    if not gaps:

        state.agent_executions[-1].status = "failed"

        state.agent_executions[-1].details = (
            "No skill gaps available. "
            "Run market analysis before generating roadmap."
        )

        state.error = (
            "No skill gaps available for roadmap generation."
        )

        return state


    role = (
        state.target_role
        or (
            state.market_fit.target_role
            if state.market_fit
            else "Target Role"
        )
    )


    # --------------------------------------------------------
    # SORT GAPS BY MARKET IMPORTANCE
    # --------------------------------------------------------

    gaps = sorted(
        gaps,
        key=lambda item: (
            float(
                getattr(
                    item,
                    "demand_percentage",
                    0,
                )
                or 0
            ),
            -int(
                getattr(
                    item,
                    "priority",
                    999,
                )
                or 999
            ),
        ),
        reverse=True,
    )


    # Maximum 9 skills for a realistic 90-day roadmap.
    selected_gaps = gaps[:9]

    tier1 = selected_gaps[:3]
    tier2 = selected_gaps[3:6]
    tier3 = selected_gaps[6:9]


    # --------------------------------------------------------
    # ROLE-SPECIFIC KNOWLEDGE
    # Used for deterministic fallback + Gemini context
    # --------------------------------------------------------

    ROLE_CONTEXT = {

        "Business Analyst": {
            "tools": [
                "Jira",
                "Confluence",
                "Microsoft Excel",
                "Microsoft Visio",
                "Power BI",
            ],
            "artifacts": [
                "BRD",
                "FRD",
                "User Stories",
                "Acceptance Criteria",
                "Process Maps",
                "Use Cases",
                "Gap Analysis",
                "Stakeholder Matrix",
                "UAT Test Cases",
            ],
            "project": (
                "Business process improvement case study "
                "for a realistic business scenario"
            ),
        },

        "Data Analyst": {
            "tools": [
                "Excel",
                "SQL",
                "Power BI",
                "Tableau",
                "Python",
                "Pandas",
            ],
            "artifacts": [
                "Cleaned Dataset",
                "SQL Queries",
                "EDA Report",
                "KPI Dashboard",
                "Data Dictionary",
                "Insight Report",
            ],
            "project": (
                "End-to-end business data analysis "
                "and dashboard project"
            ),
        },

        "Product Manager": {
            "tools": [
                "Jira",
                "Confluence",
                "Figma",
                "Excel",
            ],
            "artifacts": [
                "Product Requirement Document",
                "Product Roadmap",
                "User Stories",
                "Prioritization Matrix",
                "User Persona",
                "Success Metrics",
            ],
            "project": (
                "Product discovery and feature-prioritization case study"
            ),
        },

        "Project Manager": {
            "tools": [
                "Jira",
                "Microsoft Project",
                "Excel",
                "Confluence",
            ],
            "artifacts": [
                "Project Charter",
                "WBS",
                "Risk Register",
                "Project Schedule",
                "RACI Matrix",
                "Status Report",
            ],
            "project": (
                "End-to-end project planning and execution simulation"
            ),
        },

        "Software Engineer": {
            "tools": [
                "Git",
                "GitHub",
                "VS Code",
                "Testing Framework",
            ],
            "artifacts": [
                "Source Code",
                "README",
                "Unit Tests",
                "Architecture Diagram",
                "API Documentation",
            ],
            "project": (
                "Production-style software development project"
            ),
        },
    }


    role_context = ROLE_CONTEXT.get(
        role,
        {
            "tools": [
                "Excel",
                "Jira",
                "Documentation Tools",
            ],
            "artifacts": [
                "Portfolio Project",
                "Case Study",
                "Project Documentation",
                "Presentation",
            ],
            "project": (
                f"Practical {role} portfolio project"
            ),
        },
    )


    # --------------------------------------------------------
    # GENERIC SKILL TOPICS
    # --------------------------------------------------------

    def fallback_topics(skill):

        s = skill.lower()


        if "agile" in s or "scrum" in s:

            return [
                "Agile Manifesto and Agile principles",
                "Scrum roles and responsibilities",
                "Sprint planning and sprint lifecycle",
                "Product backlog and sprint backlog",
                "Epics and user stories",
                "Acceptance criteria",
                "Definition of Done",
                "Sprint review and retrospective",
            ]


        if "sdlc" in s:

            return [
                "SDLC phases",
                "Requirement analysis",
                "System design",
                "Development lifecycle",
                "Testing and UAT",
                "Deployment",
                "Maintenance",
                "Business Analyst responsibilities across SDLC",
            ]


        if "process mapping" in s:

            return [
                "AS-IS process mapping",
                "TO-BE process mapping",
                "Process symbols and flow logic",
                "Swimlane diagrams",
                "Decision points",
                "Bottleneck identification",
                "Process improvement opportunities",
            ]


        if "gap analysis" in s:

            return [
                "Current-state assessment",
                "Desired future state",
                "Gap identification",
                "Root-cause analysis",
                "Impact assessment",
                "Recommendation prioritization",
                "Gap-analysis documentation",
            ]


        if "use case" in s:

            return [
                "Actors",
                "System boundaries",
                "Preconditions",
                "Main flow",
                "Alternative flows",
                "Exception flows",
                "Postconditions",
                "Use-case diagrams",
            ]


        if "requirements" in s:

            return [
                "Functional requirements",
                "Non-functional requirements",
                "Requirement elicitation",
                "Stakeholder interviews",
                "Requirement prioritization",
                "Requirement validation",
                "Traceability",
                "Acceptance criteria",
            ]


        if "sql" in s:

            return [
                "SELECT and filtering",
                "JOIN operations",
                "GROUP BY",
                "Aggregations",
                "Subqueries",
                "CTEs",
                "Window functions",
                "Business-query problem solving",
            ]


        if "power bi" in s:

            return [
                "Data loading",
                "Power Query",
                "Data modeling",
                "Relationships",
                "DAX fundamentals",
                "KPI design",
                "Dashboard design",
                "Business storytelling",
            ]


        if "excel" in s:

            return [
                "Data cleaning",
                "Lookup functions",
                "Pivot tables",
                "Conditional functions",
                "Charts",
                "Data validation",
                "Business analysis",
            ]


        if "python" in s:

            return [
                "Python fundamentals",
                "Data structures",
                "Functions",
                "Pandas",
                "Data cleaning",
                "Exploratory analysis",
                "Visualization",
            ]


        return [
            f"{skill} fundamentals",
            f"Core concepts used in {role}",
            f"Common {skill} workflows",
            f"Practical application of {skill}",
            f"Industry terminology related to {skill}",
            f"Common interview scenarios involving {skill}",
        ]


    # --------------------------------------------------------
    # FALLBACK ACTIONS
    # --------------------------------------------------------

    def fallback_actions(skill, timeframe):

        return [
            RoadmapAction(
                step=1,
                action=(
                    f"Study the fundamental concepts of {skill} "
                    f"and understand how they are used by a {role}."
                ),
                expected_output=(
                    f"One-page structured notes covering the "
                    f"key concepts of {skill}."
                ),
            ),

            RoadmapAction(
                step=2,
                action=(
                    f"Review at least two realistic {role} "
                    f"examples where {skill} is applied."
                ),
                expected_output=(
                    f"Two documented examples connecting "
                    f"{skill} to real business work."
                ),
            ),

            RoadmapAction(
                step=3,
                action=(
                    f"Complete a hands-on exercise using {skill} "
                    f"in a realistic {role} scenario."
                ),
                expected_output=(
                    f"A completed practical exercise demonstrating {skill}."
                ),
            ),

            RoadmapAction(
                step=4,
                action=(
                    f"Integrate {skill} into your ongoing "
                    f"{role_context['project']}."
                ),
                expected_output=(
                    f"A portfolio artifact demonstrating practical "
                    f"use of {skill}."
                ),
            ),

            RoadmapAction(
                step=5,
                action=(
                    f"Prepare interview explanations and examples "
                    f"for {skill}."
                ),
                expected_output=(
                    f"A concise interview-ready explanation of "
                    f"{skill} with one practical example."
                ),
            ),
        ]


    # --------------------------------------------------------
    # FALLBACK INTERVIEW QUESTIONS
    # --------------------------------------------------------

    def fallback_interview_questions(skill):

        return [
            RoadmapInterviewQuestion(
                question=(
                    f"What is {skill}, and why is it important "
                    f"for a {role}?"
                ),
                what_to_cover=(
                    "Definition, purpose, business relevance "
                    "and one practical example."
                ),
            ),

            RoadmapInterviewQuestion(
                question=(
                    f"Describe a practical situation where "
                    f"you would use {skill}."
                ),
                what_to_cover=(
                    "Problem, approach, steps, output and "
                    "expected business impact."
                ),
            ),

            RoadmapInterviewQuestion(
                question=(
                    f"What challenges can occur when applying "
                    f"{skill}, and how would you handle them?"
                ),
                what_to_cover=(
                    "Common challenges, structured problem solving "
                    "and stakeholder considerations."
                ),
            ),
        ]


    # --------------------------------------------------------
    # FALLBACK RESOURCES
    # --------------------------------------------------------

    def fallback_resources(skill):

        resources = [
            RoadmapResource(
                title=f"{skill} official documentation",
                provider="Official Documentation",
                resource_type="Documentation",
                purpose=(
                    f"Learn verified terminology, concepts and "
                    f"recommended practices for {skill}."
                ),
                url="",
            ),

            RoadmapResource(
                title=f"{skill} structured learning",
                provider="Coursera / LinkedIn Learning",
                resource_type="Course",
                purpose=(
                    f"Build structured foundational and applied "
                    f"knowledge of {skill}."
                ),
                url="",
            ),
        ]


        if (
            "jira" in skill.lower()
            or "agile" in skill.lower()
            or "scrum" in skill.lower()
        ):

            resources.append(
                RoadmapResource(
                    title="Agile and Jira learning resources",
                    provider="Atlassian",
                    resource_type="Official Learning",
                    purpose=(
                        "Understand Jira workflows, Scrum boards, "
                        "backlogs, user stories and sprint practices."
                    ),
                    url="",
                )
            )


        if (
            "power bi" in skill.lower()
            or "excel" in skill.lower()
        ):

            resources.append(
                RoadmapResource(
                    title=f"{skill} learning path",
                    provider="Microsoft Learn",
                    resource_type="Official Learning",
                    purpose=(
                        f"Develop practical {skill} capability "
                        f"through guided learning."
                    ),
                    url="",
                )
            )


        return resources


    # --------------------------------------------------------
    # BUILD DETERMINISTIC FALLBACK PLAN
    # --------------------------------------------------------

    def build_fallback_plan(
        skill_gap,
        timeframe,
    ):

        skill = skill_gap.skill

        demand = float(
            skill_gap.demand_percentage
            or 0
        )


        topics = fallback_topics(
            skill
        )


        actions = fallback_actions(
            skill,
            timeframe,
        )


        tools = list(
            role_context["tools"]
        )[:4]


        artifacts = list(
            role_context["artifacts"]
        )


        exercises = [
            (
                f"Create a one-page concept map summarizing "
                f"the major components of {skill}."
            ),
            (
                f"Apply {skill} to a sample {role} scenario "
                f"and document your approach."
            ),
            (
                f"Explain {skill} in your own words as if "
                f"answering an interview question."
            ),
        ]


        deliverables = [
            (
                f"{skill} learning notes"
            ),
            (
                f"{skill} practical exercise"
            ),
            (
                f"{skill} portfolio artifact"
            ),
        ]


        if artifacts:

            deliverables.append(
                artifacts[0]
            )


        success_criteria = [
            (
                f"Explain the core concepts of {skill} "
                f"without referring to notes."
            ),
            (
                f"Demonstrate one practical {role} use case "
                f"for {skill}."
            ),
            (
                f"Produce at least one portfolio artifact "
                f"showing practical application of {skill}."
            ),
            (
                f"Answer at least three interview questions "
                f"about {skill} confidently."
            ),
        ]


        return RoadmapSkillPlan(

            skill=skill,

            priority=skill_gap.priority,

            timeframe=timeframe,

            why_it_matters=(
                f"{skill} carries a {demand:.0f}% demand weight "
                f"in the CareerLens market dataset for {role}. "
                f"Developing practical evidence in this area can "
                f"strengthen your readiness for the role."
            ),

            market_relevance=(
                f"{demand:.0f}% demand weight in the "
                f"CareerLens {role} market dataset."
            ),

            learning_objective=(
                f"Develop enough conceptual and practical knowledge "
                f"of {skill} to apply it in a realistic {role} "
                f"scenario and discuss it confidently in interviews."
            ),

            topics_to_learn=topics,

            step_by_step_actions=actions,

            tools_to_practice=tools,

            exercises=exercises,

            suggested_practice=(
                f"Study {skill}, complete guided exercises, "
                f"then apply it to a realistic {role} case."
            ),

            mini_project=(
                f"Add a {skill}-focused component to a "
                f"{role_context['project']}."
            ),

            deliverables=deliverables,

            success_criteria=success_criteria,

            portfolio_evidence=(
                f"Create and retain a documented artifact showing "
                f"how you applied {skill} in a realistic "
                f"{role} scenario."
            ),

            resume_evidence=(
                f"After you actually complete the project, you can "
                f"truthfully add evidence of your practical "
                f"{skill} work to your resume."
            ),

            resume_bullet_example=(
                f"After completion only: "
                f"'Applied {skill} in a simulated {role} project "
                f"to produce structured analysis and documented "
                f"business deliverables.'"
            ),

            linkedin_evidence=(
                f"After completion, publish a short portfolio post "
                f"explaining the problem, your {skill} approach, "
                f"the artifact created and what you learned."
            ),

            interview_questions=(
                fallback_interview_questions(
                    skill
                )
            ),

            interview_readiness_goal=(
                f"Explain {skill}, its relevance to {role}, "
                f"and demonstrate one practical example."
            ),

            recommended_resources=(
                fallback_resources(
                    skill
                )
            ),

            estimated_hours="8–12 hours",

            weekly_hours="3–4 hours",

            difficulty=(
                "Intermediate"
                if demand >= 20
                else "Foundation"
            ),

            completion_checklist=[
                f"Completed {skill} concept notes",
                f"Completed at least two {skill} exercises",
                f"Created one practical {skill} artifact",
                f"Added the artifact to the portfolio",
                f"Practiced three {skill} interview questions",
            ],

            measurable_outcome=(
                f"By the end of this phase, produce at least one "
                f"documented portfolio artifact demonstrating "
                f"practical {skill} capability."
            ),
        )


    # --------------------------------------------------------
    # PARSE LLM ACTIONS
    # --------------------------------------------------------

    def parse_actions(values):

        output = []

        if not isinstance(
            values,
            list,
        ):
            return output


        for index, item in enumerate(
            values,
            start=1,
        ):

            if isinstance(
                item,
                dict,
            ):

                output.append(
                    RoadmapAction(
                        step=int(
                            item.get(
                                "step",
                                index,
                            )
                            or index
                        ),
                        action=str(
                            item.get(
                                "action",
                                "",
                            )
                        ).strip(),
                        expected_output=str(
                            item.get(
                                "expected_output",
                                "",
                            )
                        ).strip(),
                    )
                )


            elif str(item).strip():

                output.append(
                    RoadmapAction(
                        step=index,
                        action=str(
                            item
                        ).strip(),
                        expected_output="",
                    )
                )


        return output


    # --------------------------------------------------------
    # PARSE INTERVIEW QUESTIONS
    # --------------------------------------------------------

    def parse_questions(values):

        output = []

        if not isinstance(
            values,
            list,
        ):
            return output


        for item in values:

            if isinstance(
                item,
                dict,
            ):

                question = str(
                    item.get(
                        "question",
                        "",
                    )
                ).strip()

                if question:

                    output.append(
                        RoadmapInterviewQuestion(
                            question=question,
                            what_to_cover=str(
                                item.get(
                                    "what_to_cover",
                                    "",
                                )
                            ).strip(),
                        )
                    )


            elif str(item).strip():

                output.append(
                    RoadmapInterviewQuestion(
                        question=str(
                            item
                        ).strip(),
                        what_to_cover="",
                    )
                )


        return output


    # --------------------------------------------------------
    # PARSE RESOURCES
    # --------------------------------------------------------

    def parse_resources(values):

        output = []

        if not isinstance(
            values,
            list,
        ):
            return output


        for item in values:

            if not isinstance(
                item,
                dict,
            ):
                continue


            title = str(
                item.get(
                    "title",
                    "",
                )
            ).strip()


            if not title:
                continue


            # URLs intentionally accepted only if supplied;
            # prompt explicitly prohibits fabrication.
            output.append(
                RoadmapResource(
                    title=title,
                    provider=str(
                        item.get(
                            "provider",
                            "",
                        )
                    ).strip(),
                    resource_type=str(
                        item.get(
                            "resource_type",
                            "",
                        )
                    ).strip(),
                    purpose=str(
                        item.get(
                            "purpose",
                            "",
                        )
                    ).strip(),
                    url=str(
                        item.get(
                            "url",
                            "",
                        )
                    ).strip(),
                )
            )


        return output


    # --------------------------------------------------------
    # BUILD AI-ENRICHED PLAN
    # --------------------------------------------------------

    def build_plan(
        skill_gap: SkillGapItem,
        timeframe: str,
    ) -> RoadmapSkillPlan:

        # Always create deterministic plan first.
        fallback_plan = build_fallback_plan(
            skill_gap,
            timeframe,
        )


        if not is_llm_available():

            return fallback_plan


        skill = skill_gap.skill

        demand = float(
            skill_gap.demand_percentage
            or 0
        )


        prompt = f"""
You are the Career Roadmap Agent inside CareerLens AI.

Create a highly practical learning plan for ONE skill.

TARGET ROLE:
{role}

SKILL GAP:
{skill}

CAREERLENS MARKET DATASET DEMAND WEIGHT:
{demand:.0f}%

ROADMAP PHASE:
{timeframe}

IMPORTANT FACTUAL RULES:

1. The {demand:.0f}% number is a demand weight from the CareerLens
   internal market dataset.

2. NEVER call it "{demand:.0f}% of job postings".

3. Do not invent candidate achievements.

4. Resume evidence must clearly be FUTURE evidence that can only
   be used AFTER the candidate completes the suggested work.

5. Do not fabricate URLs.

6. If you recommend a resource and do not know a verified URL,
   return an empty string for "url".

7. Make the plan specific to a {role}.

8. Avoid generic advice such as:
   "take a course"
   "learn the basics"
   "build a project"
   unless you explain exactly WHAT to learn/build.

9. The candidate should finish with concrete evidence of learning.

ROLE CONTEXT:

Useful tools:
{role_context["tools"]}

Typical portfolio artifacts:
{role_context["artifacts"]}

Suggested portfolio direction:
{role_context["project"]}

Return ONLY valid JSON.

Use EXACTLY this structure:

{{
  "why_it_matters": "",
  "learning_objective": "",

  "topics_to_learn": [
    "",
    "",
    "",
    ""
  ],

  "step_by_step_actions": [
    {{
      "step": 1,
      "action": "",
      "expected_output": ""
    }}
  ],

  "tools_to_practice": [
    ""
  ],

  "exercises": [
    "",
    ""
  ],

  "suggested_practice": "",

  "mini_project": "",

  "deliverables": [
    "",
    ""
  ],

  "success_criteria": [
    "",
    ""
  ],

  "portfolio_evidence": "",

  "resume_evidence": "",

  "resume_bullet_example": "",

  "linkedin_evidence": "",

  "interview_questions": [
    {{
      "question": "",
      "what_to_cover": ""
    }}
  ],

  "interview_readiness_goal": "",

  "recommended_resources": [
    {{
      "title": "",
      "provider": "",
      "resource_type": "",
      "purpose": "",
      "url": ""
    }}
  ],

  "estimated_hours": "",

  "weekly_hours": "",

  "difficulty": "",

  "completion_checklist": [
    "",
    ""
  ],

  "measurable_outcome": ""
}}

QUALITY REQUIREMENTS:

- 6–10 topics to learn.
- 5–8 step-by-step actions.
- 2–4 practical exercises.
- 2–4 concrete deliverables.
- 3–5 measurable success criteria.
- 2–4 interview questions.
- 2–4 learning resources.
- realistic effort estimate.
- specific mini-project.
- practical portfolio evidence.
- future-safe resume evidence.
"""


        result = _llm_safe(
            prompt=prompt,
            system=(
                "You are a professional career development strategist. "
                "Create detailed, practical and factual learning roadmaps. "
                "Return only valid JSON."
            ),
            fallback="",
        )


        if not result or "{" not in result:

            return fallback_plan


        try:

            match = re.search(
                r"\{.*\}",
                result,
                re.DOTALL,
            )


            if not match:

                return fallback_plan


            data = json.loads(
                match.group()
            )


            def clean_list(
                key,
                fallback,
            ):

                value = data.get(
                    key,
                    [],
                )

                if not isinstance(
                    value,
                    list,
                ):
                    return fallback


                cleaned = [
                    str(item).strip()
                    for item in value
                    if str(item).strip()
                ]


                return (
                    cleaned
                    if cleaned
                    else fallback
                )


            actions = parse_actions(
                data.get(
                    "step_by_step_actions",
                    [],
                )
            )


            questions = parse_questions(
                data.get(
                    "interview_questions",
                    [],
                )
            )


            resources = parse_resources(
                data.get(
                    "recommended_resources",
                    [],
                )
            )


            return RoadmapSkillPlan(

                skill=skill,

                priority=skill_gap.priority,

                timeframe=timeframe,

                why_it_matters=str(
                    data.get(
                        "why_it_matters",
                        "",
                    )
                ).strip()
                or fallback_plan.why_it_matters,

                market_relevance=(
                    f"{demand:.0f}% demand weight in the "
                    f"CareerLens {role} market dataset."
                ),

                learning_objective=str(
                    data.get(
                        "learning_objective",
                        "",
                    )
                ).strip()
                or fallback_plan.learning_objective,

                topics_to_learn=clean_list(
                    "topics_to_learn",
                    fallback_plan.topics_to_learn,
                ),

                step_by_step_actions=(
                    actions
                    or fallback_plan.step_by_step_actions
                ),

                tools_to_practice=clean_list(
                    "tools_to_practice",
                    fallback_plan.tools_to_practice,
                ),

                exercises=clean_list(
                    "exercises",
                    fallback_plan.exercises,
                ),

                suggested_practice=str(
                    data.get(
                        "suggested_practice",
                        "",
                    )
                ).strip()
                or fallback_plan.suggested_practice,

                mini_project=str(
                    data.get(
                        "mini_project",
                        "",
                    )
                ).strip()
                or fallback_plan.mini_project,

                deliverables=clean_list(
                    "deliverables",
                    fallback_plan.deliverables,
                ),

                success_criteria=clean_list(
                    "success_criteria",
                    fallback_plan.success_criteria,
                ),

                portfolio_evidence=str(
                    data.get(
                        "portfolio_evidence",
                        "",
                    )
                ).strip()
                or fallback_plan.portfolio_evidence,

                resume_evidence=str(
                    data.get(
                        "resume_evidence",
                        "",
                    )
                ).strip()
                or fallback_plan.resume_evidence,

                resume_bullet_example=str(
                    data.get(
                        "resume_bullet_example",
                        "",
                    )
                ).strip()
                or fallback_plan.resume_bullet_example,

                linkedin_evidence=str(
                    data.get(
                        "linkedin_evidence",
                        "",
                    )
                ).strip()
                or fallback_plan.linkedin_evidence,

                interview_questions=(
                    questions
                    or fallback_plan.interview_questions
                ),

                interview_readiness_goal=str(
                    data.get(
                        "interview_readiness_goal",
                        "",
                    )
                ).strip()
                or fallback_plan.interview_readiness_goal,

                recommended_resources=(
                    resources
                    or fallback_plan.recommended_resources
                ),

                estimated_hours=str(
                    data.get(
                        "estimated_hours",
                        "",
                    )
                ).strip()
                or fallback_plan.estimated_hours,

                weekly_hours=str(
                    data.get(
                        "weekly_hours",
                        "",
                    )
                ).strip()
                or fallback_plan.weekly_hours,

                difficulty=str(
                    data.get(
                        "difficulty",
                        "",
                    )
                ).strip()
                or fallback_plan.difficulty,

                completion_checklist=clean_list(
                    "completion_checklist",
                    fallback_plan.completion_checklist,
                ),

                measurable_outcome=str(
                    data.get(
                        "measurable_outcome",
                        "",
                    )
                ).strip()
                or fallback_plan.measurable_outcome,
            )


        except Exception as exc:

            print(
                "ROADMAP PLAN AI PARSE ERROR:",
                repr(exc),
            )

            return fallback_plan


    # --------------------------------------------------------
    # GENERATE 30 / 60 / 90 DAY PLANS
    # --------------------------------------------------------

    plan_30 = [
        build_plan(
            gap,
            "Days 1–30",
        )
        for gap in tier1
    ]


    plan_60 = [
        build_plan(
            gap,
            "Days 31–60",
        )
        for gap in tier2
    ]


    plan_90 = [
        build_plan(
            gap,
            "Days 61–90",
        )
        for gap in tier3
    ]


    # --------------------------------------------------------
    # PHASE SKILLS
    # --------------------------------------------------------

    tier1_names = [
        gap.skill
        for gap in tier1
    ]

    tier2_names = [
        gap.skill
        for gap in tier2
    ]

    tier3_names = [
        gap.skill
        for gap in tier3
    ]


    # --------------------------------------------------------
    # PHASE OBJECTS
    # --------------------------------------------------------

    phase_30 = RoadmapPhase(
        phase="Foundation",
        day_range="Days 1–30",
        objective=(
            f"Build strong foundations in the highest-priority "
            f"{role} skill gaps and create initial practical evidence."
        ),
        focus_skills=tier1_names,
        expected_outputs=[
            "Structured learning notes",
            "Hands-on exercises",
            "Initial portfolio artifacts",
            "Interview-ready concept explanations",
        ],
        success_definition=(
            "Candidate can explain the core concepts, complete "
            "guided exercises and demonstrate practical evidence "
            "for the first priority skills."
        ),
    )


    phase_60 = RoadmapPhase(
        phase="Applied Practice",
        day_range="Days 31–60",
        objective=(
            f"Apply intermediate {role} skills using tools, "
            f"documentation and realistic business scenarios."
        ),
        focus_skills=tier2_names,
        expected_outputs=[
            "Applied role-specific exercises",
            "Tool-based work samples",
            "Documented case-study artifacts",
            "Expanded portfolio evidence",
        ],
        success_definition=(
            "Candidate can apply the skills independently and "
            "produce professional role-relevant deliverables."
        ),
    )


    phase_90 = RoadmapPhase(
        phase="Portfolio & Job Readiness",
        day_range="Days 61–90",
        objective=(
            f"Convert learning into portfolio evidence, resume-ready "
            f"proof and interview readiness for {role} opportunities."
        ),
        focus_skills=tier3_names,
        expected_outputs=[
            "Completed portfolio case study",
            "Resume-ready project evidence",
            "Interview question bank",
            "Final role-readiness review",
        ],
        success_definition=(
            f"Candidate can demonstrate practical {role} capability "
            f"through portfolio artifacts and structured interview answers."
        ),
    )


    # --------------------------------------------------------
    # OVERALL STRATEGY
    # --------------------------------------------------------

    starting_fit = (
        state.market_fit.fit_score
        if state.market_fit
        else 0
    )


    strategy_fallback = (
        f"Your current CareerLens market-fit score for {role} is "
        f"{starting_fit:.1f}%. The first 30 days focus on the "
        f"highest-demand missing skills: "
        f"{', '.join(tier1_names) if tier1_names else 'core foundations'}. "
        f"Days 31–60 shift from learning into applied practice, "
        f"tool usage and professional deliverables. "
        f"Days 61–90 convert the learning into portfolio evidence, "
        f"resume-ready proof and interview preparation. "
        f"The goal is not simply to complete courses, but to finish "
        f"the roadmap with demonstrable evidence of {role} capability."
    )


    if is_llm_available():

        strategy = _llm_safe(
            prompt=f"""
Create a professional 4–6 sentence career-development strategy.

Target role: {role}
Current CareerLens market fit: {starting_fit:.1f}%

Days 1–30 skills:
{tier1_names}

Days 31–60 skills:
{tier2_names}

Days 61–90 skills:
{tier3_names}

Explain:
- where the candidate is starting,
- why these gaps are prioritized,
- how the 3 phases build on each other,
- what the candidate should possess after 90 days.

Do not invent candidate achievements.
Do not call CareerLens demand weights live job-posting statistics.
""",
            system=(
                "You are a professional career strategist. "
                "Provide practical, grounded career-development advice."
            ),
            fallback=strategy_fallback,
        )

    else:

        strategy = strategy_fallback


    # --------------------------------------------------------
    # PERIOD BREAKDOWN
    # --------------------------------------------------------

    day_1_skill = (
        tier1_names[0]
        if len(tier1_names) > 0
        else "core role foundations"
    )

    day_2_skill = (
        tier1_names[1]
        if len(tier1_names) > 1
        else "practical application"
    )

    day_3_skill = (
        tier1_names[2]
        if len(tier1_names) > 2
        else "portfolio practice"
    )


    daily_1_10 = (
        f"Learn the fundamentals of {day_1_skill}. "
        f"Create structured notes, complete guided exercises "
        f"and understand how the skill is used by a {role}."
    )


    daily_11_20 = (
        f"Develop {day_2_skill}. Move beyond theory by completing "
        f"a realistic {role} scenario and producing at least "
        f"one documented work sample."
    )


    daily_21_30 = (
        f"Apply {day_3_skill} and combine the first-month learning "
        f"into a small portfolio case. Review the concepts and "
        f"practice explaining them in interview format."
    )


    daily_31_60 = (
        f"Develop and apply "
        f"{', '.join(tier2_names) if tier2_names else 'intermediate role skills'}. "
        f"Use relevant tools, create professional deliverables and "
        f"expand the portfolio case with realistic applied work."
    )


    daily_61_90 = (
        f"Complete "
        f"{', '.join(tier3_names) if tier3_names else 'advanced role preparation'}. "
        f"Finalize the portfolio, document completed evidence, update "
        f"the resume only with work actually completed, and practice "
        f"role-specific interview scenarios."
    )


    # --------------------------------------------------------
    # MILESTONES
    # --------------------------------------------------------

    milestone_30 = (
        f"Complete foundational learning and practical exercises "
        f"for {', '.join(tier1_names) if tier1_names else 'priority skills'}, "
        f"with initial portfolio evidence."
    )


    milestone_60 = (
        f"Demonstrate applied capability in "
        f"{', '.join(tier2_names) if tier2_names else 'intermediate skills'} "
        f"through tool-based exercises and professional deliverables."
    )


    milestone_90 = (
        f"Complete a coherent {role} portfolio case, prepare truthful "
        f"resume evidence and become interview-ready across the "
        f"priority skills covered in the roadmap."
    )


    # --------------------------------------------------------
    # FINAL ROADMAP
    # --------------------------------------------------------

    total_skills = (
        len(plan_30)
        + len(plan_60)
        + len(plan_90)
    )


    roadmap = CareerRoadmap(

        target_role=role,

        plan_30_day=plan_30,
        plan_60_day=plan_60,
        plan_90_day=plan_90,

        phase_30=phase_30,
        phase_60=phase_60,
        phase_90=phase_90,

        daily_1_10=daily_1_10,
        daily_11_20=daily_11_20,
        daily_21_30=daily_21_30,
        daily_31_60=daily_31_60,
        daily_61_90=daily_61_90,

        overall_strategy=strategy,

        starting_point=(
            f"Current CareerLens market fit: "
            f"{starting_fit:.1f}% for {role}, with "
            f"{len(gaps)} identified skill gaps."
        ),

        target_outcome=(
            f"Build demonstrable practical capability for {role} "
            f"through structured learning, applied exercises, "
            f"portfolio evidence and interview preparation."
        ),

        milestone_30=milestone_30,
        milestone_60=milestone_60,
        milestone_90=milestone_90,

        final_portfolio_goal=(
            f"Complete at least one coherent {role} portfolio case "
            f"containing multiple documented artifacts that demonstrate "
            f"the skills developed during the roadmap."
        ),

        final_resume_goal=(
            "Update the resume only with skills and project evidence "
            "that were genuinely completed during the roadmap. "
            "Convert completed work into concise, evidence-based bullets."
        ),

        final_interview_goal=(
            f"Be able to explain the major {role} concepts covered "
            f"in the roadmap, demonstrate portfolio artifacts and answer "
            f"role-specific scenario questions using practical examples."
        ),

        final_job_readiness_goal=(
            f"Finish the 90 days with stronger market alignment, "
            f"documented {role} work samples, an updated evidence-based "
            f"resume and structured interview preparation."
        ),

        total_estimated_hours=(
            f"Approximately {total_skills * 8}–{total_skills * 12} "
            f"hours across 90 days"
        ),

        recommended_weekly_commitment=(
            "8–12 hours per week, divided between learning, "
            "hands-on practice, portfolio work and interview preparation."
        ),

        roadmap_summary=(
            f"This roadmap prioritizes {total_skills} skill gaps across "
            f"three phases: foundations, applied practice, and portfolio/job "
            f"readiness. Each skill includes learning topics, practical "
            f"actions, deliverables, success criteria, portfolio evidence "
            f"and interview preparation."
        ),
    )


    # --------------------------------------------------------
    # SAVE STATE
    # --------------------------------------------------------

    state.career_roadmap = roadmap

    state.error = ""

    state.agent_executions[-1].status = "completed"

    state.agent_executions[-1].details = (
        f"Professional roadmap generated for {role} | "
        f"Skills planned: {total_skills} | "
        f"Days 1–30: {len(plan_30)} | "
        f"Days 31–60: {len(plan_60)} | "
        f"Days 61–90: {len(plan_90)} | "
        f"Detailed learning actions, deliverables, portfolio evidence "
        f"and interview preparation generated."
    )


    return state

    # ============================================================
# CAREERLENS - PROFESSIONAL INTERVIEW COACH AGENT V2
# Paste this COMPLETE block at the END of core/agents.py
# ============================================================

def interview_coach_node(state: CareerLensState) -> CareerLensState:
    """
    CareerLens Interview Coach Agent V2

    Generates 60 personalized interview questions:
    - HR: 10
    - Technical: 10
    - Project: 10
    - Behavioral: 10
    - Scenario: 10
    - Weak-Area: 10

    Questions are grounded in:
    - target role
    - candidate profile
    - resume skills
    - experience
    - projects
    - market-fit skill gaps

    The agent does NOT invent candidate experience.
    """

    import json
    import re

    from core.models import (
        InterviewPreparation,
        InterviewQuestion,
    )

    # --------------------------------------------------------
    # LOG START
    # --------------------------------------------------------

    state = _log(
        state,
        agent="Interview Coach Agent",
        intent="prepare_interview",
        action=(
            f"Generating 60 personalized interview questions "
            f"for {state.target_role}"
        ),
        tool="professional_interview_coach_v2",
        source=(
            "candidate_profile + resume_skills + projects + "
            "experience + market_skill_gaps"
        ),
        status="running",
    )

    role = (
        state.target_role
        or (
            state.market_fit.target_role
            if state.market_fit
            else "Target Role"
        )
    )

    profile = state.candidate_profile

    # --------------------------------------------------------
    # CANDIDATE CONTEXT
    # --------------------------------------------------------

    candidate_name = ""

    skills = []

    projects = []

    experience = []

    education = []

    strengths = []

    gaps = []


    if profile:

        candidate_name = (
            profile.name
            or ""
        )

        skills = list(
            profile.all_skills
            or []
        )

        strengths = (
            list(
                profile.business_skills
                or []
            )
            +
            list(
                profile.technical_skills
                or []
            )
            +
            list(
                profile.soft_skills
                or []
            )
        )

        for project in (
            profile.projects
            or []
        ):

            project_text = (
                project.name
                or project.description
                or "Resume Project"
            )

            if project.description:

                project_text += (
                    f" - {project.description}"
                )

            projects.append(
                project_text
            )


        for exp in (
            profile.experience
            or []
        ):

            exp_text = " - ".join(
                [
                    value
                    for value in [
                        exp.title,
                        exp.company,
                    ]
                    if value
                ]
            )

            if exp_text:

                experience.append(
                    exp_text
                )


        for edu in (
            profile.education
            or []
        ):

            edu_text = " - ".join(
                [
                    value
                    for value in [
                        edu.degree,
                        edu.field,
                        edu.institution,
                    ]
                    if value
                ]
            )

            if edu_text:

                education.append(
                    edu_text
                )


    # --------------------------------------------------------
    # MARKET GAPS
    # --------------------------------------------------------

    if (
        state.market_fit
        and state.market_fit.missing_skills
    ):

        sorted_gaps = sorted(
            state.market_fit.missing_skills,
            key=lambda item:
                item.demand_percentage,
            reverse=True,
        )

        gaps = [
            item.skill
            for item in sorted_gaps[:15]
        ]


    # --------------------------------------------------------
    # CLEAN UNIQUE LIST
    # --------------------------------------------------------

    def unique_items(values):

        output = []

        seen = set()

        for value in values:

            value = str(
                value
            ).strip()

            if not value:
                continue

            key = value.lower()

            if key in seen:
                continue

            seen.add(key)

            output.append(
                value
            )

        return output


    skills = unique_items(
        skills
    )[:20]

    strengths = unique_items(
        strengths
    )[:15]

    projects = unique_items(
        projects
    )[:8]

    experience = unique_items(
        experience
    )[:8]

    education = unique_items(
        education
    )[:5]

    gaps = unique_items(
        gaps
    )[:15]


    # --------------------------------------------------------
    # ROLE-SPECIFIC TECHNICAL TOPICS
    # --------------------------------------------------------

    ROLE_TOPICS = {

        "Business Analyst": [
            "Requirements Gathering",
            "BRD and FRD",
            "User Stories",
            "Acceptance Criteria",
            "Use Cases",
            "Process Mapping",
            "Gap Analysis",
            "Stakeholder Management",
            "Agile and Scrum",
            "SDLC",
            "UAT",
            "Jira",
            "SQL",
            "Excel",
            "Power BI",
        ],

        "Data Analyst": [
            "SQL",
            "Excel",
            "Power BI",
            "Tableau",
            "Python",
            "Pandas",
            "Data Cleaning",
            "Exploratory Data Analysis",
            "Statistics",
            "Probability",
            "Hypothesis Testing",
            "Data Visualization",
            "KPI Design",
            "Dashboard Design",
            "Business Insights",
        ],

        "Product Manager": [
            "Product Strategy",
            "Product Roadmap",
            "User Research",
            "Product Requirements",
            "Prioritization",
            "User Stories",
            "Agile",
            "Product Metrics",
            "A/B Testing",
            "Stakeholder Management",
            "Market Research",
            "Product Analytics",
        ],

        "Project Manager": [
            "Project Planning",
            "Scope Management",
            "Risk Management",
            "Stakeholder Management",
            "WBS",
            "Scheduling",
            "Agile",
            "Scrum",
            "Budget Management",
            "RACI",
            "Change Management",
            "Project Monitoring",
        ],
    }


    role_topics = ROLE_TOPICS.get(
        role,
        skills[:15]
        or gaps[:15]
        or [
            "Role Fundamentals",
            "Problem Solving",
            "Communication",
            "Project Work",
            "Tools and Technologies",
        ],
    )


    # --------------------------------------------------------
    # FALLBACK QUESTION BUILDER
    # --------------------------------------------------------

    def make_question(
        category,
        question,
        framework,
        tags,
    ):

        return InterviewQuestion(
            category=category,
            question=question,
            answer_framework=framework,
            tags=tags,
        )


    # --------------------------------------------------------
    # HR - 10
    # --------------------------------------------------------

    hr_questions = [

        make_question(
            "HR",
            (
                f"Tell me about yourself and why you are "
                f"interested in a {role} position."
            ),
            (
                "Use Present -> Past -> Future. Start with your "
                "current background, connect relevant education, "
                "experience, projects and skills, then explain why "
                f"{role} is your next career step. Keep the answer "
                "around 90-120 seconds."
            ),
            [
                "introduction",
                "hr",
                role,
            ],
        ),

        make_question(
            "HR",
            "What are your greatest strengths?",
            (
                "Choose 2-3 genuine strengths supported by your resume. "
                "For each strength, give one short example showing how "
                "you demonstrated it. Connect the strengths to the "
                f"{role} position."
            ),
            [
                "strengths",
                "hr",
            ],
        ),

        make_question(
            "HR",
            "What is one weakness you are currently working on?",
            (
                "Choose a real but manageable weakness. Explain what "
                "you recognized, what action you are taking to improve, "
                "and what progress you have made. Avoid fake weaknesses "
                "such as 'I work too hard'."
            ),
            [
                "weakness",
                "self-awareness",
            ],
        ),

        make_question(
            "HR",
            f"Why do you want to work as a {role}?",
            (
                "Connect three things: your existing background, the "
                f"work performed by a {role}, and your longer-term "
                "career direction. Use evidence from your projects or "
                "skills rather than giving a generic answer."
            ),
            [
                "motivation",
                role,
            ],
        ),

        make_question(
            "HR",
            "Why should we hire you?",
            (
                "Give a 3-part answer: relevant capability, evidence "
                "from your experience/projects, and the value you can "
                "bring while continuing to learn. Do not claim skills "
                "that are not supported by your resume."
            ),
            [
                "hire-me",
                "value",
            ],
        ),

        make_question(
            "HR",
            "Where do you see yourself in the next three to five years?",
            (
                f"Describe realistic progression within the {role} "
                "career path. Focus on increasing responsibility, "
                "stronger domain knowledge and measurable contribution "
                "rather than only titles or salary."
            ),
            [
                "career-goals",
                "hr",
            ],
        ),

        make_question(
            "HR",
            "Tell me about a time you had to work under pressure.",
            (
                "Use STAR: Situation -> Task -> Action -> Result. "
                "Choose a genuine academic, internship, project or "
                "professional example. Spend most of the answer on "
                "your actions."
            ),
            [
                "pressure",
                "STAR",
            ],
        ),

        make_question(
            "HR",
            "How do you prioritize when you have multiple deadlines?",
            (
                "Explain your actual method: understand urgency and "
                "impact, break work into tasks, estimate effort, "
                "prioritize dependencies, communicate risks and "
                "track progress. Add one genuine example if possible."
            ),
            [
                "prioritization",
                "time-management",
            ],
        ),

        make_question(
            "HR",
            "Describe a disagreement you had with a teammate and how you handled it.",
            (
                "Use STAR. Keep the focus on professional disagreement, "
                "active listening, facts, collaboration and resolution. "
                "Do not blame the other person."
            ),
            [
                "conflict",
                "teamwork",
                "STAR",
            ],
        ),

        make_question(
            "HR",
            "Do you have any questions for us?",
            (
                "Ask 2-3 thoughtful questions about role expectations, "
                "team structure, first 90-day priorities, learning "
                "opportunities or how success is measured. Avoid asking "
                "only about salary or leave in the first interview."
            ),
            [
                "closing",
                "hr",
            ],
        ),
    ]


    # --------------------------------------------------------
    # TECHNICAL - 10
    # --------------------------------------------------------

    technical_questions = []

    technical_source = unique_items(
        role_topics
        + skills
    )

    if not technical_source:

        technical_source = [
            "core role concepts"
        ]


    for index in range(10):

        topic = technical_source[
            index % len(
                technical_source
            )
        ]


        if index % 3 == 0:

            question = (
                f"Explain {topic} and describe how it is "
                f"used by a {role}."
            )

            framework = (
                f"Start with a clear definition of {topic}. "
                f"Explain its purpose, the typical workflow, "
                f"and one realistic {role} example. Mention tools "
                "or outputs where relevant."
            )


        elif index % 3 == 1:

            question = (
                f"Walk me through a practical example where "
                f"you would use {topic}."
            )

            framework = (
                "Structure the answer as Problem -> Approach -> "
                "Steps -> Output -> Business impact. If you have "
                "genuine resume evidence, use it. Otherwise answer "
                "as a hypothetical scenario."
            )


        else:

            question = (
                f"What common mistakes or challenges occur with "
                f"{topic}, and how would you handle them?"
            )

            framework = (
                f"Identify 2-3 realistic challenges related to {topic}, "
                "explain their impact, and describe a structured way "
                f"a {role} should address them."
            )


        technical_questions.append(
            make_question(
                "Technical",
                question,
                framework,
                [
                    "technical",
                    topic,
                    role,
                ],
            )
        )


    # --------------------------------------------------------
    # PROJECT - 10
    # --------------------------------------------------------

    project_questions = []

    project_source = (
        projects
        if projects
        else [
            "your most relevant project"
        ]
    )


    project_prompts = [
        (
            "Walk me through {project}.",
            (
                "Use Problem -> Objective -> Your Role -> Approach -> "
                "Tools -> Key Decisions -> Outcome. Clearly separate "
                "your own contribution from the team's work."
            ),
        ),
        (
            "What business or user problem were you trying to solve in {project}?",
            (
                "Explain the original problem, who was affected, "
                "why it mattered, and how the project addressed it."
            ),
        ),
        (
            "What was your specific contribution to {project}?",
            (
                "State exactly what you personally did. Mention "
                "responsibilities, decisions, analysis, implementation "
                "or documentation that you can genuinely defend."
            ),
        ),
        (
            "What was the most difficult challenge in {project} and how did you solve it?",
            (
                "Use STAR. Explain the challenge, alternatives considered, "
                "your action and the final result or learning."
            ),
        ),
        (
            "Which tools or technologies did you use in {project}, and why?",
            (
                "Name only tools genuinely used. Explain the purpose of "
                "each tool and why it was suitable for the task."
            ),
        ),
        (
            "How did you validate the quality or correctness of the output in {project}?",
            (
                "Discuss testing, validation, review, reconciliation, "
                "feedback or quality checks actually relevant to the project."
            ),
        ),
        (
            "If you had more time, what would you improve in {project}?",
            (
                "Identify realistic limitations and explain the next "
                "improvement you would prioritize and why."
            ),
        ),
        (
            "What did you learn from {project}?",
            (
                "Cover one technical learning, one problem-solving "
                "learning and one teamwork/business learning where applicable."
            ),
        ),
        (
            "How would you explain {project} to a non-technical stakeholder?",
            (
                "Avoid implementation jargon. Explain the problem, solution "
                "and value in simple business language."
            ),
        ),
        (
            "How is {project} relevant to the {role} position?",
            (
                "Map the project to 2-3 responsibilities or skills expected "
                f"from a {role}. Do not force connections that are not real."
            ),
        ),
    ]


    for index in range(10):

        project = project_source[
            index % len(
                project_source
            )
        ]

        template, framework = (
            project_prompts[index]
        )

        project_questions.append(
            make_question(
                "Project",
                template.format(
                    project=project,
                    role=role,
                ),
                framework,
                [
                    "project",
                    role,
                ],
            )
        )


    # --------------------------------------------------------
    # BEHAVIORAL - 10
    # --------------------------------------------------------

    behavioral_data = [
        (
            "Tell me about a time you worked successfully as part of a team.",
            "Use STAR. Focus on your contribution, collaboration and result.",
            ["teamwork", "STAR"],
        ),
        (
            "Tell me about a time you received critical feedback.",
            "Use STAR. Explain the feedback, how you responded, what you changed and what you learned.",
            ["feedback", "STAR"],
        ),
        (
            "Describe a situation where you had to learn something quickly.",
            "Use STAR. Explain why rapid learning was needed, your learning approach and how you applied it.",
            ["learning", "adaptability"],
        ),
        (
            "Tell me about a mistake you made and how you handled it.",
            "Use STAR. Own the mistake, explain corrective action and prevention. Do not shift blame.",
            ["mistake", "ownership"],
        ),
        (
            "Describe a time you showed initiative without being asked.",
            "Use STAR. Explain what you noticed, why you acted, what you did and the outcome.",
            ["initiative", "STAR"],
        ),
        (
            "Tell me about a time requirements or priorities changed unexpectedly.",
            "Use STAR. Explain how you reassessed priorities, communicated and adapted your work.",
            ["change", "adaptability"],
        ),
        (
            "Describe a situation where you had incomplete information but still had to make progress.",
            "Explain assumptions, information gathering, risk management and communication.",
            ["ambiguity", "problem-solving"],
        ),
        (
            "Tell me about a time you had to communicate a complex idea simply.",
            "Use STAR. Explain the audience, complexity, communication method and result.",
            ["communication", "STAR"],
        ),
        (
            "Describe a time you had to manage competing priorities.",
            "Use STAR and explain how you assessed urgency, impact, dependencies and deadlines.",
            ["prioritization", "STAR"],
        ),
        (
            "Tell me about a situation where your first approach did not work.",
            "Use STAR. Explain what failed, how you diagnosed it, what you changed and what you learned.",
            ["resilience", "problem-solving"],
        ),
    ]


    behavioral_questions = [
        make_question(
            "Behavioral",
            question,
            framework,
            tags,
        )
        for (
            question,
            framework,
            tags,
        ) in behavioral_data
    ]


    # --------------------------------------------------------
    # SCENARIO - 10
    # --------------------------------------------------------

    scenario_data = [
        (
            f"You join a new team as a {role} and receive an unclear requirement. What would you do?",
            (
                "Clarify objective and stakeholders, identify missing "
                "information, ask structured questions, document assumptions, "
                "confirm understanding and define next steps."
            ),
        ),
        (
            "Two stakeholders give you conflicting priorities. How would you handle the situation?",
            (
                "Understand both objectives, assess impact and urgency, "
                "identify decision authority, facilitate alignment and "
                "document the agreed priority."
            ),
        ),
        (
            "You discover an important issue one day before a deadline. What would you do?",
            (
                "Assess severity and impact, identify options, communicate "
                "early, prioritize the critical fix and document residual risk."
            ),
        ),
        (
            "A stakeholder rejects your analysis or recommendation. How would you respond?",
            (
                "Understand the objection, review evidence and assumptions, "
                "ask clarifying questions, consider alternatives and align "
                "on decision criteria."
            ),
        ),
        (
            "You are assigned a task using a tool you have never used before. What would you do?",
            (
                "Clarify expected output, identify minimum required features, "
                "use official documentation/training, practice on a small "
                "example and seek review before final delivery."
            ),
        ),
        (
            "Your manager gives you three urgent tasks at the same time. How would you prioritize them?",
            (
                "Compare business impact, deadline, dependencies, effort and "
                "risk. Confirm priorities with the manager where necessary "
                "and communicate the execution plan."
            ),
        ),
        (
            "The data or information provided to you appears inconsistent. What would you do?",
            (
                "Validate sources, identify inconsistencies, quantify the "
                "impact, clarify with owners, document assumptions and avoid "
                "presenting uncertain information as fact."
            ),
        ),
        (
            "A teammate is repeatedly delaying a dependency required for your work. How would you handle it?",
            (
                "Communicate directly, understand the blocker, agree on a "
                "realistic commitment, document dependencies and escalate "
                "constructively only if necessary."
            ),
        ),
        (
            "A client asks for a major change late in the project. What would you do?",
            (
                "Clarify the requested change, perform impact analysis, "
                "assess scope/time/cost implications, discuss options and "
                "obtain approval before changing the baseline."
            ),
        ),
        (
            f"You have 30 minutes to present your {role} analysis to senior management. How would you prepare?",
            (
                "Lead with the business objective, select only decision-relevant "
                "insights, support them with evidence, state recommendations "
                "clearly and prepare for likely questions."
            ),
        ),
    ]


    scenario_questions = [
        make_question(
            "Scenario",
            question,
            framework,
            [
                "scenario",
                role,
            ],
        )
        for (
            question,
            framework,
        ) in scenario_data
    ]


    # --------------------------------------------------------
    # WEAK-AREA - 10
    # --------------------------------------------------------

    weak_questions = []

    weak_source = (
        gaps
        if gaps
        else role_topics
    )


    if not weak_source:

        weak_source = [
            "a skill you are currently developing"
        ]


    for index in range(10):

        skill = weak_source[
            index % len(
                weak_source
            )
        ]


        if index % 2 == 0:

            question = (
                f"Your profile currently has limited evidence of "
                f"{skill}. Explain what {skill} is and why it "
                f"matters for a {role}."
            )

            framework = (
                "Be transparent that this is an area you are developing. "
                f"Give a correct explanation of {skill}, describe its "
                f"relevance to {role}, and explain the practical steps "
                "you are taking to improve."
            )


        else:

            question = (
                f"Suppose you had to use {skill} in a "
                f"{role} assignment tomorrow. How would you approach it?"
            )

            framework = (
                "Do not pretend to have experience you do not have. "
                "Explain how you would clarify the task, learn the required "
                "concepts, use documentation/examples, build a small test, "
                "validate your work and seek feedback."
            )


        weak_questions.append(
            make_question(
                "Weak-Area",
                question,
                framework,
                [
                    "skill-gap",
                    skill,
                    role,
                ],
            )
        )


    # --------------------------------------------------------
    # OPTIONAL AI ENRICHMENT
    # --------------------------------------------------------
    # We already have a guaranteed deterministic set of 60.
    # Gemini is used only to improve preparation strategy,
    # not to risk losing the required question counts.
    # --------------------------------------------------------

    all_questions = (
        hr_questions
        + technical_questions
        + project_questions
        + behavioral_questions
        + scenario_questions
        + weak_questions
    )


    strategy_fallback = (
        f"Prepare for the {role} interview in six areas: HR, "
        f"technical knowledge, projects, behavioral examples, "
        f"business scenarios and current skill gaps. "
        f"Practice HR answers in concise 60-120 second responses, "
        f"use STAR for behavioral questions, and structure technical "
        f"answers as definition -> approach -> example -> business relevance. "
        f"For project questions, discuss only work genuinely supported "
        f"by your resume. For weak areas, be transparent and explain "
        f"how you are actively developing the skill."
    )


    if is_llm_available():

        strategy = _llm_safe(
            prompt=f"""
Create a concise professional interview preparation strategy.

Target role: {role}

Candidate skills:
{skills}

Candidate projects:
{projects}

Candidate experience:
{experience}

Highest-priority skill gaps:
{gaps}

The candidate will receive:
10 HR questions
10 Technical questions
10 Project questions
10 Behavioral questions
10 Scenario questions
10 Weak-Area questions

Write approximately 5 useful sentences explaining how the
candidate should prepare and practice.

Do not invent candidate experience.
""",
            system=(
                "You are a professional interview coach. "
                "Give practical, concise and factual preparation advice."
            ),
            fallback=strategy_fallback,
        )

    else:

        strategy = strategy_fallback


    # --------------------------------------------------------
    # FOCUS AREAS
    # --------------------------------------------------------

    focus_areas = unique_items(
        (
            role_topics[:6]
            + gaps[:6]
            + skills[:4]
        )
    )[:12]


    # --------------------------------------------------------
    # CREATE RESULT
    # --------------------------------------------------------

    interview_prep = InterviewPreparation(
        target_role=role,
        questions=all_questions,
        preparation_strategy=strategy,
        focus_areas=focus_areas,
    )


    state.interview_prep = (
        interview_prep
    )

    state.error = ""


    # --------------------------------------------------------
    # LOG COMPLETE
    # --------------------------------------------------------

    state.agent_executions[-1].status = (
        "completed"
    )

    state.agent_executions[-1].details = (
        f"Generated 60 personalized interview questions for {role} | "
        f"HR: {len(hr_questions)} | "
        f"Technical: {len(technical_questions)} | "
        f"Project: {len(project_questions)} | "
        f"Behavioral: {len(behavioral_questions)} | "
        f"Scenario: {len(scenario_questions)} | "
        f"Weak-Area: {len(weak_questions)}"
    )


    return state
# ============================================================
# CAREERLENS V2 AGENT GRAPH REFRESH
# Must stay at the END of core/agents.py
# ============================================================

# The original LangGraph may already have been compiled using
# older Career Roadmap / Interview Coach function references.
# Reset the cached graph AFTER the V2 agent definitions above
# so the next workflow execution rebuilds the graph using V2.

_graph = None