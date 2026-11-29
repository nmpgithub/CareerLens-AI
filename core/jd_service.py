"""
CareerLens AI - JD Analysis Service
Deterministic JD extraction + weighted match scoring.
"""
from __future__ import annotations
import re
from core.models import (
    JDAnalysis,
    JDMatchResult,
    CandidateProfile,
)
from core.resume_parser import _extract_skills_from_section, ALL_KNOWN_SKILLS


# ─────────────────────────────────────────────
# JD REQUIREMENT EXTRACTION
# ─────────────────────────────────────────────
def extract_jd_requirements(jd_text: str) -> JDAnalysis:
    """
    Extract structured requirements from a job description.
    Uses pattern matching for sections + skill taxonomy for skills.
    """
    if not jd_text or not jd_text.strip():
        return JDAnalysis()

    text = jd_text.strip()
    text_lower = text.lower()

    # Extract skills using existing taxonomy
    found_skills = _extract_skills_from_section(text, ALL_KNOWN_SKILLS)

    # Classify as required vs preferred based on context
    required_skills = []
    preferred_skills = []

    # Lines with "must have", "required", "essential"
    required_keywords = r"(must\s+have|required|essential|necessary|mandatory|minimum\s+qualifications?)"
    preferred_keywords = r"(preferred|nice\s+to\s+have|bonus|plus|advantageous|desirable|ideally)"

    for skill in found_skills:
        # Find the sentence containing this skill
        skill_lower = skill.lower()
        # Check if it appears in a "required" context
        snippets = re.findall(r"[^\n]{0,80}" + re.escape(skill_lower) + r"[^\n]{0,80}", text_lower)
        in_required = any(re.search(required_keywords, s, re.I) for s in snippets)
        in_preferred = any(re.search(preferred_keywords, s, re.I) for s in snippets)

        if in_preferred and not in_required:
            preferred_skills.append(skill)
        else:
            required_skills.append(skill)

    # If we can't distinguish, put all in required
    if not required_skills and not preferred_skills:
        required_skills = found_skills

    # Experience requirements
    exp_matches = re.findall(
        r"(\d+\+?\s*(?:to\s*\d+)?\s*years?\s+(?:of\s+)?(?:experience|exp\.?))",
        text, re.I
    )

    # Qualifications
    qual_patterns = [
        r"(bachelor['\s]*s?|master['\s]*s?|mba|b\.?tech|m\.?tech|ph\.?d)\s+(?:degree\s+)?(?:in\s+)?([a-z\s,]+?)(?:\n|,|or|and)",
    ]
    qualifications = []
    for pat in qual_patterns:
        for m in re.finditer(pat, text, re.I):
            qualifications.append(m.group().strip())

    # Responsibilities section
    responsibilities = []
    resp_match = re.search(
        r"(?:responsibilities?|duties|what\s+you.ll\s+do|role|you\s+will)[:\s]*\n((?:.*\n){1,20})",
        text, re.I
    )
    if resp_match:
        for line in resp_match.group(1).split("\n"):
            clean = re.sub(r"^[•\-\*▪◦→]\s*", "", line.strip())
            if len(clean) > 15:
                responsibilities.append(clean)

    # ATS Keywords: all found skills + important JD terms
    ats_keywords = list(set(required_skills + preferred_skills))
    # Also add domain/tool-specific terms not in taxonomy
    domain_terms = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", text)
    ats_keywords = list(set(ats_keywords))

    # Role title detection
    title_match = re.search(
        r"(?:position|role|job\s+title|hiring\s+for)[:\s]+([^\n]{5,60})",
        text, re.I
    )
    if not title_match:
        # First non-trivial line
        for line in text.split("\n")[:5]:
            if len(line.strip()) > 5:
                title_match_simple = line.strip()
                break

    # Seniority
    seniority = "Mid-Level"
    if re.search(r"\b(senior|sr\.?|lead|principal|staff)\b", text, re.I):
        seniority = "Senior"
    elif re.search(r"\b(junior|jr\.?|entry.level|fresher|graduate|intern)\b", text, re.I):
        seniority = "Junior/Entry"

    return JDAnalysis(
        raw_jd=jd_text,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        tools_platforms=[s for s in required_skills + preferred_skills
                        if any(t in s.lower() for t in ["sql", "python", "power bi", "tableau", "excel", "jira", "azure", "aws"])],
        responsibilities=responsibilities[:10],
        qualifications=qualifications[:5],
        experience_requirements=exp_matches[:3],
        ats_keywords=ats_keywords[:25],
        seniority_level=seniority,
        role_title=(title_match.group(1).strip() if hasattr(title_match, 'group') and title_match else ""),
    )


# ─────────────────────────────────────────────
# JD MATCH SCORING
# ─────────────────────────────────────────────
def calculate_jd_match(
    candidate: CandidateProfile,
    jd: JDAnalysis,
) -> JDMatchResult:
    """
    Deterministic JD match score calculation.

    Scoring weights:
    - Required skills match: 60%
    - Preferred skills match: 20%
    - Experience alignment: 10%
    - Qualification alignment: 10%
    """
    if not jd.required_skills and not jd.preferred_skills:
        return JDMatchResult(
            match_score=0.0,
            score_explanation="No requirements could be extracted from the JD.",
        )

    candidate_skill_set = {s.lower().strip() for s in candidate.all_skills}

    # --- Required skill matching ---
    required = [s for s in jd.required_skills if s]
    matched_req = []
    missing_req = []
    for skill in required:
        if skill.lower().strip() in candidate_skill_set:
            matched_req.append(skill)
        else:
            missing_req.append(skill)

    req_score = (len(matched_req) / len(required) * 60) if required else 60.0

    # --- Preferred skill matching ---
    preferred = [s for s in jd.preferred_skills if s]
    matched_pref = []
    for skill in preferred:
        if skill.lower().strip() in candidate_skill_set:
            matched_pref.append(skill)

    pref_score = (len(matched_pref) / len(preferred) * 20) if preferred else 15.0

    # --- Experience alignment ---
    exp_score = 10.0
    exp_alignment = "Sufficient experience"
    if jd.experience_requirements:
        req_years_matches = re.findall(r"(\d+)", " ".join(jd.experience_requirements))
        if req_years_matches:
            min_req_years = min(int(y) for y in req_years_matches)
            if candidate.years_of_experience >= min_req_years:
                exp_score = 10.0
                exp_alignment = f"Your {candidate.years_of_experience} years meets the {min_req_years}+ year requirement."
            elif candidate.years_of_experience >= min_req_years * 0.6:
                exp_score = 6.0
                exp_alignment = f"Your {candidate.years_of_experience} years is below the {min_req_years}+ year requirement but partially meets it."
            else:
                exp_score = 3.0
                exp_alignment = f"Your {candidate.years_of_experience} years is significantly below the {min_req_years}+ year requirement."

    # --- Qualification alignment ---
    qual_score = 10.0
    qual_alignment = "Education requirements appear met"
    if jd.qualifications:
        edu_text = " ".join([e.degree + " " + e.field for e in candidate.education]).lower()
        if any(q.lower()[:8] in edu_text for q in jd.qualifications):
            qual_score = 10.0
            qual_alignment = "Your educational qualifications align with the requirements."
        else:
            qual_score = 5.0
            qual_alignment = "Educational qualifications could not be fully confirmed."

    # --- Total score ---
    total = round(req_score + pref_score + exp_score + qual_score, 2)
    total = min(total, 100.0)

    # --- Partially matched ---
    partially_matched = []
    for skill in missing_req:
        # Check for partial / related match
        for c_skill in candidate.all_skills:
            if skill.lower() in c_skill.lower() or c_skill.lower() in skill.lower():
                partially_matched.append(f"{skill} (partial: {c_skill})")
                break

    # ATS keywords missing
    missing_ats = [kw for kw in jd.ats_keywords if kw.lower() not in candidate_skill_set]

    # Strongest/weakest
    strongest = matched_req[:3] + matched_pref[:2]
    weakest = missing_req[:3]

    # Recommendations
    recommendations = []
    for skill in missing_req[:5]:
        recommendations.append(f"Add '{skill}' to your resume if you have this skill or related experience.")
    if missing_ats[:3]:
        recommendations.append(f"Include these ATS keywords: {', '.join(missing_ats[:3])}.")

    explanation = (
        f"JD Match Score: {total}%\n"
        f"• Required skills matched: {len(matched_req)}/{len(required)} ({req_score:.1f}/60 pts)\n"
        f"• Preferred skills matched: {len(matched_pref)}/{len(preferred)} ({pref_score:.1f}/20 pts)\n"
        f"• Experience alignment: {exp_score:.1f}/10 pts\n"
        f"• Qualification alignment: {qual_score:.1f}/10 pts"
    )

    return JDMatchResult(
        match_score=total,
        matched_requirements=matched_req,
        partially_matched=partially_matched,
        missing_requirements=missing_req,
        missing_ats_keywords=missing_ats[:10],
        experience_alignment=exp_alignment,
        qualification_alignment=qual_alignment,
        strongest_areas=strongest,
        weakest_areas=weakest,
        recommendations=recommendations,
        score_explanation=explanation,
    )
