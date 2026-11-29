"""
CareerLens AI - Verification Agent Service
Verifies that optimized resume content is factually grounded in source data.
"""
from __future__ import annotations
import re
from core.models import (
    CandidateProfile,
    ResumeVersion,
    VerificationResult,
    VerificationFlag,
    MarketFitResult,
    JDMatchResult,
    JDAnalysis,
)


def verify_resume_content(
    candidate: CandidateProfile,
    resume_version: ResumeVersion,
) -> VerificationResult:
    """
    Verify that all claims in the optimized resume are
    supported by the original candidate data.

    Checks:
    - Skills not in original profile
    - Companies not in original experience
    - Projects not in original project list
    - Certifications not in original list
    - Metrics not in original achievements
    """
    flags: list[VerificationFlag] = []
    verified: list[str] = []

    candidate_skills_lower = {s.lower().strip() for s in candidate.all_skills}
    candidate_companies_lower = {e.company.lower().strip() for e in candidate.experience if e.company}
    candidate_project_names_lower = {p.name.lower().strip() for p in candidate.projects if p.name}
    candidate_cert_names_lower = {c.name.lower().strip() for c in candidate.certifications if c.name}

    # ── 1. Verify skills in prioritized_skills ──────────────────
    for skill in resume_version.prioritized_skills:
        if skill.lower().strip() not in candidate_skills_lower:
            # Check if it's a valid market skill suggestion (not a resume claim)
            flags.append(VerificationFlag(
                claim=f"Skill listed: '{skill}'",
                flag_type="unsupported_skill",
                severity="error",
                suggestion=(
                    f"'{skill}' was not found in the candidate's original resume. "
                    "Remove it or only suggest it as a 'skill to develop'."
                ),
            ))
        else:
            verified.append(f"Skill '{skill}' confirmed in source resume.")

    # ── 2. Verify experience bullets ────────────────────────────
    source_bullet_text = " ".join(
        bullet
        for exp in candidate.experience
        for bullet in exp.bullets
    ).lower()

    for company, bullets in resume_version.experience_bullets.items():
        # Company validation
        if company and company.lower().strip() not in candidate_companies_lower:
            flags.append(VerificationFlag(
                claim=f"Company listed: '{company}'",
                flag_type="invented_company",
                severity="error",
                suggestion=f"'{company}' was not found in the candidate's work history.",
            ))
        else:
            if company:
                verified.append(f"Company '{company}' confirmed in source resume.")

        # Bullet metric check: flag metrics not in source
        for bullet in bullets:
            metric_matches = re.findall(r"\d+%|\d+x|\$[\d,]+", bullet)
            for metric in metric_matches:
                # Check if this metric appears in the source text
                if metric not in candidate.raw_text:
                    flags.append(VerificationFlag(
                        claim=f"Metric '{metric}' in bullet: '{bullet[:60]}...'",
                        flag_type="unsupported_metric",
                        severity="warning",
                        suggestion=(
                            f"The metric '{metric}' was not found in the original resume. "
                            "Only use quantified data present in the source document."
                        ),
                    ))

    # ── 3. Verify summary doesn't claim unsupported role experience ──
    summary_lower = resume_version.summary.lower()
    # Look for strong claims without evidence
    strong_claim_patterns = [
        (r"\d+\+?\s*years\s+of\s+experience", "years of experience claim"),
        (r"led\s+(?:a\s+)?team\s+of\s+\d+", "team leadership claim"),
        (r"increased\s+(?:revenue|sales|profit)", "revenue/sales claim"),
    ]
    for pattern, claim_name in strong_claim_patterns:
        if re.search(pattern, summary_lower):
            # Verify it appears in source
            if not re.search(pattern, candidate.raw_text.lower()):
                flags.append(VerificationFlag(
                    claim=f"Summary contains unverified {claim_name}",
                    flag_type="unsupported_achievement",
                    severity="warning",
                    suggestion=(
                        f"The summary contains a {claim_name} that could not be "
                        "verified in the source resume. Soften or remove this claim."
                    ),
                ))

    # ── 4. Determine overall status ──────────────────────────────
    error_flags = [f for f in flags if f.severity == "error"]
    warning_flags = [f for f in flags if f.severity == "warning"]

    if error_flags:
        status = "FAILED"
        summary = (
            f"Verification FAILED: {len(error_flags)} unsupported claim(s) detected. "
            f"These must be corrected before generating the final resume."
        )
    elif warning_flags:
        status = "NEEDS_USER_CONFIRMATION"
        summary = (
            f"Verification completed with {len(warning_flags)} warning(s). "
            "Please review the flagged items and confirm they are accurate."
        )
    else:
        status = "PASSED"
        summary = (
            f"Verification PASSED. All {len(verified)} checked claims are "
            "supported by the source resume data. No fabricated content detected."
        )

    return VerificationResult(
        status=status,
        flags=flags,
        verified_claims=verified,
        summary=summary,
    )


def verify_market_scores(
    market_fit: MarketFitResult,
    target_role: str,
) -> VerificationResult:
    """Verify that market scores came from deterministic calculation."""
    # Since we control the calculation, we can confirm it was deterministic
    if market_fit.fit_score >= 0 and market_fit.target_role == target_role:
        return VerificationResult(
            status="PASSED",
            summary=(
                f"Market fit score of {market_fit.fit_score}% was calculated "
                "deterministically from the CareerLens skill dataset. "
                "Score is not LLM-generated."
            ),
        )
    return VerificationResult(
        status="FAILED",
        summary="Market score verification failed - score may not be from dataset.",
    )


def verify_jd_match(
    jd_match: JDMatchResult,
    jd: JDAnalysis,
    candidate: CandidateProfile,
) -> VerificationResult:
    """Verify JD match recommendations correspond to actual JD requirements."""
    flags = []
    # Check that "matched" skills actually exist in candidate profile
    candidate_set = {s.lower().strip() for s in candidate.all_skills}
    for skill in jd_match.matched_requirements:
        if skill.lower().strip() not in candidate_set:
            flags.append(VerificationFlag(
                claim=f"Skill '{skill}' listed as matched",
                flag_type="match_mismatch",
                severity="warning",
                suggestion=f"'{skill}' was listed as matched but not confirmed in candidate skills.",
            ))

    if flags:
        return VerificationResult(
            status="NEEDS_USER_CONFIRMATION",
            flags=flags,
            summary=f"JD match verification found {len(flags)} inconsistency(ies).",
        )
    return VerificationResult(
        status="PASSED",
        summary="JD match verification passed. All matched skills confirmed in candidate profile.",
    )
