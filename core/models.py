"""
CareerLens AI - Core Data Models
Pydantic models for structured data flow through the multi-agent system.
"""

from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


# ============================================================
# CANDIDATE PROFILE
# ============================================================

class EducationEntry(BaseModel):
    degree: str = ""
    field: str = ""
    institution: str = ""
    year: str = ""
    gpa: str = ""


class ExperienceEntry(BaseModel):
    title: str = ""
    company: str = ""
    start: str = ""
    end: str = ""
    is_internship: bool = False
    bullets: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class ProjectEntry(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(default_factory=list)
    outcome: str = ""
    metric: str = ""


class CertificationEntry(BaseModel):
    name: str = ""
    issuer: str = ""
    year: str = ""


class SkillExtraction(BaseModel):
    skill: str
    category: str = ""
    context: str = ""
    evidence: str = ""


class AchievementExtraction(BaseModel):
    description: str
    metric: str = ""
    skill_context: str = ""


class CandidateProfile(BaseModel):
    """
    Fully structured candidate profile extracted from resume.
    """

    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    github: str = ""
    summary: str = ""

    education: list[EducationEntry] = Field(
        default_factory=list
    )

    experience: list[ExperienceEntry] = Field(
        default_factory=list
    )

    projects: list[ProjectEntry] = Field(
        default_factory=list
    )

    certifications: list[CertificationEntry] = Field(
        default_factory=list
    )

    technical_skills: list[str] = Field(
        default_factory=list
    )

    business_skills: list[str] = Field(
        default_factory=list
    )

    soft_skills: list[str] = Field(
        default_factory=list
    )

    tools: list[str] = Field(
        default_factory=list
    )

    all_skills: list[str] = Field(
        default_factory=list
    )

    achievements: list[AchievementExtraction] = Field(
        default_factory=list
    )

    leadership: list[str] = Field(
        default_factory=list
    )

    domains: list[str] = Field(
        default_factory=list
    )

    years_of_experience: float = 0.0
    is_student: bool = False
    raw_text: str = ""
    extraction_confidence: float = 0.0


# ============================================================
# MARKET FIT
# ============================================================

class SkillMarketData(BaseModel):
    skill: str
    category: str = ""
    demand_percentage: float = 0.0
    demand_level: str = ""
    is_matched: bool = False
    priority: int = 0


class MarketFitResult(BaseModel):
    """
    Result from Market Intelligence Agent.
    """

    target_role: str
    fit_score: float

    matched_skills: list[SkillMarketData] = Field(
        default_factory=list
    )

    missing_skills: list[SkillMarketData] = Field(
        default_factory=list
    )

    priority_gaps: list[SkillMarketData] = Field(
        default_factory=list
    )

    total_role_skills: int = 0
    matched_count: int = 0
    missing_count: int = 0

    recommendation_tier: str = ""
    summary_explanation: str = ""


# ============================================================
# JD ANALYSIS
# ============================================================

class JDAnalysis(BaseModel):
    """
    Extracted and analyzed job description.
    """

    raw_jd: str = ""

    required_skills: list[str] = Field(
        default_factory=list
    )

    preferred_skills: list[str] = Field(
        default_factory=list
    )

    tools_platforms: list[str] = Field(
        default_factory=list
    )

    responsibilities: list[str] = Field(
        default_factory=list
    )

    qualifications: list[str] = Field(
        default_factory=list
    )

    experience_requirements: list[str] = Field(
        default_factory=list
    )

    domain_requirements: list[str] = Field(
        default_factory=list
    )

    ats_keywords: list[str] = Field(
        default_factory=list
    )

    seniority_level: str = ""
    role_title: str = ""


class JDMatchResult(BaseModel):
    """
    Result from JD Match Agent.
    """

    match_score: float = 0.0

    matched_requirements: list[str] = Field(
        default_factory=list
    )

    partially_matched: list[str] = Field(
        default_factory=list
    )

    missing_requirements: list[str] = Field(
        default_factory=list
    )

    missing_ats_keywords: list[str] = Field(
        default_factory=list
    )

    experience_alignment: str = ""
    qualification_alignment: str = ""

    strongest_areas: list[str] = Field(
        default_factory=list
    )

    weakest_areas: list[str] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )

    score_explanation: str = ""


# ============================================================
# SKILL GAP
# ============================================================

class SkillGapItem(BaseModel):
    skill: str
    priority: int = 1
    demand_percentage: float = 0.0

    why_it_matters: str = ""
    market_relevance: str = ""
    learning_objective: str = ""
    suggested_practice: str = ""
    mini_project: str = ""
    measurable_outcome: str = ""


# ============================================================
# RESUME VERSION
# ============================================================

class OptimizedBullet(BaseModel):
    original: str
    optimized: str
    rationale: str = ""


class ResumeVersion(BaseModel):
    """
    AI-optimized resume version.
    """

    target_role: str
    template: str

    candidate_name: str = ""
    contact_line: str = ""
    summary: str = ""

    experience_bullets: dict[str, list[str]] = Field(
        default_factory=dict
    )

    optimized_bullets: list[OptimizedBullet] = Field(
        default_factory=list
    )

    prioritized_skills: list[str] = Field(
        default_factory=list
    )

    prioritized_projects: list[str] = Field(
        default_factory=list
    )

    section_order: list[str] = Field(
        default_factory=list
    )

    added_keywords: list[str] = Field(
        default_factory=list
    )

    generation_notes: str = ""


# ============================================================
# PROFESSIONAL CAREER ROADMAP
# ============================================================

class RoadmapResource(BaseModel):
    """
    Recommended learning resource.

    Resource names should be grounded and generic unless
    the system has verified a specific resource.
    """

    title: str = ""
    provider: str = ""
    resource_type: str = ""
    purpose: str = ""
    url: str = ""


class RoadmapAction(BaseModel):
    """
    Individual practical action inside a skill roadmap.
    """

    step: int = 1
    action: str = ""
    expected_output: str = ""


class RoadmapInterviewQuestion(BaseModel):
    """
    Interview question connected to a roadmap skill.
    """

    question: str = ""
    what_to_cover: str = ""


class RoadmapSkillPlan(BaseModel):
    """
    Detailed learning plan for one priority skill.

    Market-demand numbers remain owned by MarketFitResult.
    This model focuses on what the candidate should actually do.
    """

    # Core identity
    skill: str
    priority: int = 1
    timeframe: str = ""

    # Existing fields kept for backward compatibility
    why_it_matters: str = ""
    market_relevance: str = ""
    learning_objective: str = ""
    suggested_practice: str = ""
    mini_project: str = ""
    measurable_outcome: str = ""

    # --------------------------------------------------------
    # NEW: DETAILED LEARNING CONTENT
    # --------------------------------------------------------

    topics_to_learn: list[str] = Field(
        default_factory=list
    )

    step_by_step_actions: list[RoadmapAction] = Field(
        default_factory=list
    )

    tools_to_practice: list[str] = Field(
        default_factory=list
    )

    exercises: list[str] = Field(
        default_factory=list
    )

    deliverables: list[str] = Field(
        default_factory=list
    )

    success_criteria: list[str] = Field(
        default_factory=list
    )

    # --------------------------------------------------------
    # PORTFOLIO / CAREER EVIDENCE
    # --------------------------------------------------------

    portfolio_evidence: str = ""

    resume_evidence: str = ""

    resume_bullet_example: str = ""

    linkedin_evidence: str = ""

    # --------------------------------------------------------
    # INTERVIEW READINESS
    # --------------------------------------------------------

    interview_questions: list[
        RoadmapInterviewQuestion
    ] = Field(
        default_factory=list
    )

    interview_readiness_goal: str = ""

    # --------------------------------------------------------
    # LEARNING RESOURCES
    # --------------------------------------------------------

    recommended_resources: list[
        RoadmapResource
    ] = Field(
        default_factory=list
    )

    # --------------------------------------------------------
    # EFFORT
    # --------------------------------------------------------

    estimated_hours: str = ""

    weekly_hours: str = ""

    difficulty: str = ""

    # --------------------------------------------------------
    # COMPLETION
    # --------------------------------------------------------

    completion_checklist: list[str] = Field(
        default_factory=list
    )


class RoadmapPhase(BaseModel):
    """
    High-level information about one roadmap phase.
    """

    phase: str = ""
    day_range: str = ""
    objective: str = ""

    focus_skills: list[str] = Field(
        default_factory=list
    )

    expected_outputs: list[str] = Field(
        default_factory=list
    )

    success_definition: str = ""


class CareerRoadmap(BaseModel):
    """
    Complete personalized 30/60/90-day roadmap.
    """

    target_role: str
    recommended_weekly_commitment: str = "8-12 hours/week"

    # --------------------------------------------------------
    # SKILL PLANS
    # --------------------------------------------------------

    plan_30_day: list[RoadmapSkillPlan] = Field(
        default_factory=list
    )

    plan_60_day: list[RoadmapSkillPlan] = Field(
        default_factory=list
    )

    plan_90_day: list[RoadmapSkillPlan] = Field(
        default_factory=list
    )

    # --------------------------------------------------------
    # PHASE SUMMARIES
    # --------------------------------------------------------

    phase_30: Optional[RoadmapPhase] = None
    phase_60: Optional[RoadmapPhase] = None
    phase_90: Optional[RoadmapPhase] = None

    # --------------------------------------------------------
    # DAILY / PERIOD FOCUS
    # --------------------------------------------------------

    daily_1_10: str = ""
    daily_11_20: str = ""
    daily_21_30: str = ""
    daily_31_60: str = ""
    daily_61_90: str = ""

    # --------------------------------------------------------
    # STRATEGY
    # --------------------------------------------------------

    overall_strategy: str = ""

    starting_point: str = ""

    target_outcome: str = ""

    # --------------------------------------------------------
    # MILESTONES
    # --------------------------------------------------------

    milestone_30: str = ""
    milestone_60: str = ""
    milestone_90: str = ""

    # --------------------------------------------------------
    # FINAL CAREER READINESS OUTPUTS
    # --------------------------------------------------------

    final_portfolio_goal: str = ""

    final_resume_goal: str = ""

    final_interview_goal: str = ""

    final_job_readiness_goal: str = ""

    # --------------------------------------------------------
    # ROADMAP SUMMARY
    # --------------------------------------------------------

    total_estimated_hours: str = ""

    recommended_weekly_commitment: str = ""

    roadmap_summary: str = ""


# ============================================================
# INTERVIEW PREP
# ============================================================

class InterviewQuestion(BaseModel):
    category: str
    question: str
    answer_framework: str = ""

    tags: list[str] = Field(
        default_factory=list
    )


class InterviewPreparation(BaseModel):
    target_role: str

    questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    preparation_strategy: str = ""

    focus_areas: list[str] = Field(
        default_factory=list
    )


# ============================================================
# VERIFICATION
# ============================================================

class VerificationFlag(BaseModel):
    claim: str

    flag_type: str

    severity: str = "warning"

    suggestion: str = ""


class VerificationResult(BaseModel):
    status: str = "PASSED"

    flags: list[VerificationFlag] = Field(
        default_factory=list
    )

    verified_claims: list[str] = Field(
        default_factory=list
    )

    summary: str = ""


# ============================================================
# AGENT EXECUTION LOG
# ============================================================

class AgentExecution(BaseModel):

    timestamp: str = Field(
        default_factory=lambda:
            datetime.now().strftime(
                "%H:%M:%S"
            )
    )

    agent: str
    intent: str

    tool_used: str = ""
    data_source: str = ""
    action: str = ""

    status: str = "running"

    verification_status: str = ""

    duration_ms: int = 0

    details: str = ""


# ============================================================
# LANGGRAPH STATE
# ============================================================

class CareerLensState(BaseModel):
    """
    Shared state passed through the CareerLens
    LangGraph multi-agent workflow.
    """

    # --------------------------------------------------------
    # INPUT
    # --------------------------------------------------------

    intent: str = ""

    target_role: str = ""

    resume_text: str = ""

    jd_text: str = ""

    user_query: str = ""

    selected_template: str = "Classic ATS"


    # --------------------------------------------------------
    # PROCESSED OUTPUTS
    # --------------------------------------------------------

    candidate_profile: Optional[
        CandidateProfile
    ] = None

    market_fit: Optional[
        MarketFitResult
    ] = None

    jd_analysis: Optional[
        JDAnalysis
    ] = None

    jd_match: Optional[
        JDMatchResult
    ] = None

    skill_gaps: list[
        SkillGapItem
    ] = Field(
        default_factory=list
    )

    resume_version: Optional[
        ResumeVersion
    ] = None

    career_roadmap: Optional[
        CareerRoadmap
    ] = None

    interview_prep: Optional[
        InterviewPreparation
    ] = None

    verification: Optional[
        VerificationResult
    ] = None


    # --------------------------------------------------------
    # ROUTING
    # --------------------------------------------------------

    next_agent: str = ""

    error: str = ""

    llm_response: str = ""


    # --------------------------------------------------------
    # EXECUTION LOG
    # --------------------------------------------------------

    agent_executions: list[
        AgentExecution
    ] = Field(
        default_factory=list
    )


    class Config:
        arbitrary_types_allowed = True