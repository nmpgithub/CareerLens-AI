"""
CareerLens AI — AI Career Assistant
Conversational career intelligence using the user's
CareerLens profile, market analysis, roadmap and interview prep.
"""

import os
import sys
from html import escape
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="AI Career Assistant | CareerLens AI",
    page_icon=":material/chat:",
    layout="wide",
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    notice,
)

from core.llm_config import (
    is_llm_available,
    llm_invoke,
)

from core.models import CareerLensState


# ============================================================
# UI
# ============================================================

inject_css()
sidebar_branding()


page_header(
    "AI Career Assistant",
    "Ask anything about your career. Answers draw on your resume analysis, "
    "market fit, skill gaps, roadmap, JD analysis and interview preparation.",
)


# ============================================================
# LOAD CAREERLENS STATE
# ============================================================

def load_career_state():

    if "cl_state" not in st.session_state:
        return None

    try:

        return CareerLensState(
            **st.session_state["cl_state"]
        )

    except Exception as exc:

        print(
            "CAREER ASSISTANT STATE ERROR:",
            repr(exc),
        )

        return None


# ============================================================
# BUILD STRUCTURED CAREER CONTEXT
# ============================================================

def build_career_context(state):

    if state is None:

        return (
            "No resume analysis is currently available."
        )

    sections = []


    # --------------------------------------------------------
    # TARGET ROLE
    # --------------------------------------------------------

    target_role = (
        state.target_role
        or (
            state.market_fit.target_role
            if state.market_fit
            else ""
        )
    )

    if target_role:

        sections.append(
            f"TARGET ROLE:\n{target_role}"
        )


    # --------------------------------------------------------
    # CANDIDATE PROFILE
    # --------------------------------------------------------

    if state.candidate_profile:

        profile = state.candidate_profile

        candidate_lines = []

        if profile.name:

            candidate_lines.append(
                f"Candidate name: {profile.name}"
            )

        if profile.years_of_experience:

            candidate_lines.append(
                f"Experience: "
                f"{profile.years_of_experience} years"
            )

        if profile.is_student:

            candidate_lines.append(
                "Candidate status: Student / early-career candidate"
            )

        if profile.all_skills:

            candidate_lines.append(
                "Resume skills: "
                + ", ".join(
                    profile.all_skills[:30]
                )
            )

        if profile.technical_skills:

            candidate_lines.append(
                "Technical skills: "
                + ", ".join(
                    profile.technical_skills[:20]
                )
            )

        if profile.business_skills:

            candidate_lines.append(
                "Business skills: "
                + ", ".join(
                    profile.business_skills[:20]
                )
            )

        if profile.tools:

            candidate_lines.append(
                "Tools: "
                + ", ".join(
                    profile.tools[:20]
                )
            )


        if profile.experience:

            exp_lines = []

            for exp in profile.experience[:6]:

                text = " | ".join(
                    [
                        value
                        for value in [
                            exp.title,
                            exp.company,
                            (
                                f"{exp.start} - {exp.end}"
                                if exp.start or exp.end
                                else ""
                            ),
                        ]
                        if value
                    ]
                )

                if text:

                    exp_lines.append(
                        text
                    )

            if exp_lines:

                candidate_lines.append(
                    "Experience entries:\n- "
                    + "\n- ".join(exp_lines)
                )


        if profile.projects:

            project_lines = []

            for project in profile.projects[:8]:

                text = project.name

                if project.description:

                    text += (
                        f": {project.description}"
                    )

                if text:

                    project_lines.append(
                        text
                    )

            if project_lines:

                candidate_lines.append(
                    "Resume projects:\n- "
                    + "\n- ".join(project_lines)
                )


        if profile.education:

            education_lines = []

            for edu in profile.education[:5]:

                text = " | ".join(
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

                if text:

                    education_lines.append(
                        text
                    )

            if education_lines:

                candidate_lines.append(
                    "Education:\n- "
                    + "\n- ".join(
                        education_lines
                    )
                )


        if candidate_lines:

            sections.append(
                "CANDIDATE PROFILE:\n"
                + "\n".join(
                    candidate_lines
                )
            )


    # --------------------------------------------------------
    # MARKET FIT
    # --------------------------------------------------------

    if state.market_fit:

        mf = state.market_fit

        market_lines = [
            (
                f"Role: {mf.target_role}"
            ),
            (
                f"Market fit score: "
                f"{mf.fit_score:.1f}%"
            ),
            (
                f"Fit tier: "
                f"{mf.recommendation_tier}"
            ),
            (
                f"Matched skills: "
                f"{mf.matched_count}"
            ),
            (
                f"Missing skills: "
                f"{mf.missing_count}"
            ),
        ]


        if mf.matched_skills:

            matched = sorted(
                mf.matched_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:12]

            market_lines.append(
                "Strongest matched market skills:\n- "
                +
                "\n- ".join(
                    [
                        (
                            f"{item.skill} "
                            f"({item.demand_percentage:.0f}% "
                            f"CareerLens demand weight)"
                        )
                        for item in matched
                    ]
                )
            )


        if mf.missing_skills:

            missing = sorted(
                mf.missing_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:15]

            market_lines.append(
                "Priority missing skills:\n- "
                +
                "\n- ".join(
                    [
                        (
                            f"{item.skill} "
                            f"({item.demand_percentage:.0f}% "
                            f"CareerLens demand weight)"
                        )
                        for item in missing
                    ]
                )
            )


        if mf.summary_explanation:

            market_lines.append(
                "Market analysis explanation: "
                + mf.summary_explanation
            )


        sections.append(
            "MARKET FIT ANALYSIS:\n"
            + "\n".join(
                market_lines
            )
        )


    # --------------------------------------------------------
    # JD MATCH
    # --------------------------------------------------------

    if state.jd_match:

        jd = state.jd_match

        jd_lines = [
            (
                f"JD match score: "
                f"{jd.match_score:.1f}%"
            )
        ]


        if jd.matched_requirements:

            jd_lines.append(
                "Matched JD requirements: "
                + ", ".join(
                    jd.matched_requirements[:12]
                )
            )


        if jd.missing_requirements:

            jd_lines.append(
                "Missing JD requirements: "
                + ", ".join(
                    jd.missing_requirements[:12]
                )
            )


        if jd.missing_ats_keywords:

            jd_lines.append(
                "Missing ATS keywords: "
                + ", ".join(
                    jd.missing_ats_keywords[:12]
                )
            )


        sections.append(
            "JOB DESCRIPTION ANALYSIS:\n"
            + "\n".join(jd_lines)
        )


    # --------------------------------------------------------
    # CAREER ROADMAP
    # --------------------------------------------------------

    if state.career_roadmap:

        roadmap = state.career_roadmap

        roadmap_lines = []


        if roadmap.overall_strategy:

            roadmap_lines.append(
                "Overall strategy: "
                + roadmap.overall_strategy
            )


        if roadmap.plan_30_day:

            roadmap_lines.append(
                "Days 1-30 skills: "
                + ", ".join(
                    [
                        item.skill
                        for item in roadmap.plan_30_day
                    ]
                )
            )


        if roadmap.plan_60_day:

            roadmap_lines.append(
                "Days 31-60 skills: "
                + ", ".join(
                    [
                        item.skill
                        for item in roadmap.plan_60_day
                    ]
                )
            )


        if roadmap.plan_90_day:

            roadmap_lines.append(
                "Days 61-90 skills: "
                + ", ".join(
                    [
                        item.skill
                        for item in roadmap.plan_90_day
                    ]
                )
            )


        if roadmap.target_outcome:

            roadmap_lines.append(
                "90-day target outcome: "
                + roadmap.target_outcome
            )


        if roadmap_lines:

            sections.append(
                "CAREER ROADMAP:\n"
                + "\n".join(
                    roadmap_lines
                )
            )


    # --------------------------------------------------------
    # INTERVIEW PREP
    # --------------------------------------------------------

    if state.interview_prep:

        prep = state.interview_prep

        interview_lines = []


        if prep.preparation_strategy:

            interview_lines.append(
                "Preparation strategy: "
                + prep.preparation_strategy
            )


        if prep.focus_areas:

            interview_lines.append(
                "Interview focus areas: "
                + ", ".join(
                    prep.focus_areas[:15]
                )
            )


        if prep.questions:

            categories = {}

            for question in prep.questions:

                categories[
                    question.category
                ] = (
                    categories.get(
                        question.category,
                        0,
                    )
                    + 1
                )


            interview_lines.append(
                "Interview question bank: "
                +
                ", ".join(
                    [
                        f"{category}: {count}"
                        for category, count
                        in categories.items()
                    ]
                )
            )


        if interview_lines:

            sections.append(
                "INTERVIEW PREPARATION:\n"
                + "\n".join(
                    interview_lines
                )
            )


    return (
        "\n\n".join(sections)
        if sections
        else (
            "No usable CareerLens analysis "
            "is currently available."
        )
    )


# ============================================================
# FALLBACK RESPONSE
# IMPORTANT: DEFINED BEFORE CHAT PROCESSING
# ============================================================

def fallback_response(
    query,
    state,
):

    q = query.lower()


    if state is None:

        return (
            "I don't currently have a resume analysis to use. "
            "Please run **Resume Analyzer** first so I can give "
            "you personalized career guidance."
        )


    # --------------------------------------------------------
    # MARKET FIT
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "fit",
            "score",
            "market score",
            "market fit",
        ]
    ):

        if state.market_fit:

            mf = state.market_fit

            missing = sorted(
                mf.missing_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:5]


            matched = sorted(
                mf.matched_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:5]


            response = (
                f"### Your Market Fit\n\n"
                f"Your current CareerLens market-fit score for "
                f"**{mf.target_role} is {mf.fit_score:.1f}%** "
                f"({mf.recommendation_tier}).\n\n"
            )


            if matched:

                response += (
                    "#### Strongest matched skills\n"
                )

                for item in matched:

                    response += (
                        f"- **{item.skill}** — "
                        f"{item.demand_percentage:.0f}% "
                        f"CareerLens demand weight\n"
                    )


            if missing:

                response += (
                    "\n#### Highest-priority gaps\n"
                )

                for item in missing:

                    response += (
                        f"- **{item.skill}** — "
                        f"{item.demand_percentage:.0f}% "
                        f"CareerLens demand weight\n"
                    )


            response += (
                "\nYour score is demand-weighted, so missing "
                "higher-demand skills affects the score more than "
                "missing lower-demand skills."
            )


            return response


    # --------------------------------------------------------
    # SKILL GAPS
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "gap",
            "missing",
            "learn first",
            "skills should",
            "skill gap",
        ]
    ):

        if (
            state.market_fit
            and state.market_fit.missing_skills
        ):

            gaps = sorted(
                state.market_fit.missing_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:10]


            response = (
                f"### Priority skill gaps for "
                f"{state.market_fit.target_role}\n\n"
            )


            for index, item in enumerate(
                gaps,
                start=1,
            ):

                response += (
                    f"{index}. **{item.skill}** — "
                    f"{item.demand_percentage:.0f}% "
                    f"CareerLens demand weight\n"
                )


            response += (
                "\nI would prioritize the highest-demand gaps "
                "first and build practical evidence through "
                "projects rather than only adding skill names "
                "to your resume."
            )


            return response


    # --------------------------------------------------------
    # STRENGTHS
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "strength",
            "strongest",
            "good at",
            "matched skill",
        ]
    ):

        if (
            state.market_fit
            and state.market_fit.matched_skills
        ):

            matched = sorted(
                state.market_fit.matched_skills,
                key=lambda item:
                    item.demand_percentage,
                reverse=True,
            )[:10]


            response = (
                f"### Your strongest matched skills for "
                f"{state.market_fit.target_role}\n\n"
            )


            for item in matched:

                response += (
                    f"- **{item.skill}** — "
                    f"{item.demand_percentage:.0f}% "
                    f"CareerLens demand weight\n"
                )


            return response


    # --------------------------------------------------------
    # ROADMAP
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "roadmap",
            "30 days",
            "60 days",
            "90 days",
            "plan",
        ]
    ):

        if state.career_roadmap:

            roadmap = state.career_roadmap

            response = (
                f"### Your {roadmap.target_role} roadmap\n\n"
            )


            if roadmap.plan_30_day:

                response += (
                    "**Days 1–30:** "
                    + ", ".join(
                        [
                            item.skill
                            for item in roadmap.plan_30_day
                        ]
                    )
                    + "\n\n"
                )


            if roadmap.plan_60_day:

                response += (
                    "**Days 31–60:** "
                    + ", ".join(
                        [
                            item.skill
                            for item in roadmap.plan_60_day
                        ]
                    )
                    + "\n\n"
                )


            if roadmap.plan_90_day:

                response += (
                    "**Days 61–90:** "
                    + ", ".join(
                        [
                            item.skill
                            for item in roadmap.plan_90_day
                        ]
                    )
                    + "\n\n"
                )


            if roadmap.overall_strategy:

                response += (
                    "**Strategy:** "
                    + roadmap.overall_strategy
                )


            return response


        return (
            "Your roadmap has not been generated yet. "
            "Open **Career Roadmap** and generate your "
            "personalized 30/60/90-day plan first."
        )


    # --------------------------------------------------------
    # INTERVIEW
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "interview",
            "question",
            "prepare me",
        ]
    ):

        if state.interview_prep:

            prep = state.interview_prep

            response = (
                f"### Interview preparation for "
                f"{prep.target_role}\n\n"
            )


            if prep.preparation_strategy:

                response += (
                    prep.preparation_strategy
                    + "\n\n"
                )


            if prep.focus_areas:

                response += (
                    "**Priority focus areas:** "
                    + ", ".join(
                        prep.focus_areas[:10]
                    )
                )


            return response


        return (
            "Open **Interview Coach** to generate your "
            "personalized interview question bank."
        )


    # --------------------------------------------------------
    # RESUME
    # --------------------------------------------------------

    if any(
        keyword in q
        for keyword in [
            "resume",
            "cv",
            "ats",
        ]
    ):

        return (
            "I can use your CareerLens analysis to help identify "
            "which skills and projects deserve emphasis. For a "
            "fully generated role-targeted document, use "
            "**AI Resume Studio**, which keeps optimization "
            "grounded in your source resume."
        )


    # --------------------------------------------------------
    # DEFAULT
    # --------------------------------------------------------

    return (
        "I have access to your CareerLens analysis and can help "
        "you understand your **market fit, matched skills, skill "
        "gaps, roadmap, resume strategy, JD match and interview "
        "preparation**. Ask me a specific question about any of "
        "those areas."
    )


# ============================================================
# CURRENT STATE
# ============================================================

career_state = load_career_state()

career_context = build_career_context(
    career_state
)


# ============================================================
# STATUS
# ============================================================

if (
    career_state
    and career_state.candidate_profile
):

    role = (
        career_state.market_fit.target_role
        if career_state.market_fit
        else career_state.target_role
    )

    notice(
        "Personalized career context loaded",
        (
            f"Target role: <strong>{escape(str(role))}</strong>"
            if role
            else ""
        ),
        tone="success",
    )

else:

    notice(
        "No resume analysis is currently loaded",
        "Run <strong>Resume Analyzer</strong> first for personalized responses.",
        tone="warning",
    )


# ============================================================
# INITIAL CHAT MESSAGE
# ============================================================

if "chat_messages" not in st.session_state:

    if (
        career_state
        and career_state.candidate_profile
    ):

        candidate_name = (
            career_state.candidate_profile.name
            or "there"
        )

        role = (
            career_state.market_fit.target_role
            if career_state.market_fit
            else career_state.target_role
        )


        fit_text = ""

        if career_state.market_fit:

            fit_text = (
                f" Your current CareerLens market fit for "
                f"**{career_state.market_fit.target_role} is "
                f"{career_state.market_fit.fit_score:.1f}%**."
            )


        welcome = (
            f"Hello **{candidate_name}**! I'm CareerLens AI."
            f"{fit_text}\n\n"
            "I can use your current CareerLens analysis to help with:\n\n"
            "- your **market-fit score** and what affects it\n"
            "- your **strongest matched skills**\n"
            "- your **priority skill gaps**\n"
            "- your **30/60/90-day roadmap**\n"
            "- your **resume and JD match**\n"
            "- your **interview preparation**\n\n"
            "What would you like to work on?"
        )

    else:

        welcome = (
            "Hello! I'm CareerLens AI, your career intelligence "
            "assistant.\n\n"
            "For personalized guidance, run **Resume Analyzer** first. "
            "After that I can use your actual market fit, skills and "
            "gaps in this conversation."
        )


    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": welcome,
        }
    ]


# ============================================================
# DISPLAY CHAT
# ============================================================

for message in (
    st.session_state.chat_messages
):

    avatar = (
        ":material/smart_toy:"
        if message["role"] == "assistant"
        else ":material/person:"
    )

    with st.chat_message(
        message["role"],
        avatar=avatar,
    ):

        st.markdown(
            message["content"]
        )


# ============================================================
# EXAMPLE QUESTIONS
# ============================================================

if len(
    st.session_state.chat_messages
) == 1:

    section_header(
        "",
        "Try asking CareerLens",
        "",
    )


    examples = [
        "Why is my market fit score what it is?",
        "What are my top 5 skill gaps and why?",
        "What are my strongest skills for my target role?",
        "What should I focus on in the next 30 days?",
        "How should I prepare for my interview?",
        "How can I improve my resume for my target role?",
    ]


    columns = st.columns(3)


    for index, prompt in enumerate(
        examples
    ):

        with columns[
            index % 3
        ]:

            if st.button(
                prompt,
                key=f"assistant_example_{index}",
                use_container_width=True,
            ):

                st.session_state[
                    "pending_career_prompt"
                ] = prompt

                st.rerun()


# ============================================================
# GET INPUT
# ============================================================

typed_input = st.chat_input(
    "Ask CareerLens AI..."
)

pending_input = st.session_state.pop(
    "pending_career_prompt",
    None,
)

user_input = (
    typed_input
    or pending_input
)


# ============================================================
# PROCESS INPUT
# ============================================================

if user_input:

    st.session_state.chat_messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )


    with st.chat_message(
        "user",
        avatar=":material/person:",
    ):

        st.markdown(
            user_input
        )


    with st.chat_message(
        "assistant",
        avatar=":material/smart_toy:",
    ):

        with st.spinner(
            "CareerLens AI is analyzing your career context..."
        ):

            # ------------------------------------------------
            # AI RESPONSE
            # ------------------------------------------------

            if is_llm_available():

                history = "\n".join(
                    [
                        (
                            "User"
                            if message["role"] == "user"
                            else "Assistant"
                        )
                        + ": "
                        + message["content"][:700]
                        for message
                        in st.session_state.chat_messages[-6:]
                    ]
                )


                system_prompt = """
You are CareerLens AI, a professional career intelligence assistant.

You are given structured CareerLens analysis about the candidate.

RULES:

1. Ground personalized claims ONLY in the supplied CareerLens context.

2. Never invent candidate skills, achievements, experience,
   education, projects, metrics or certifications.

3. CareerLens market-demand percentages are INTERNAL DATASET
   demand weights. Never call them percentages of live job postings.

4. Distinguish clearly between:
   - skills already supported by the candidate's resume
   - missing skills
   - skills recommended for future learning

5. If recommending a future resume bullet, clearly state that the
   candidate should use it only after completing the suggested work.

6. Give actionable answers rather than generic motivation.

7. When the user asks about a score, explain the factors affecting it.

8. When the user asks about skill gaps, prioritize them using the
   CareerLens demand weights supplied in context.

9. When the user asks about interview preparation, use the candidate's
   actual skills/projects and known weak areas when available.

10. If information is absent from context, say that CareerLens does not
    currently have that information.

Use clean markdown and concise professional language.
"""


                prompt = f"""
CAREERLENS CANDIDATE CONTEXT

{career_context}

RECENT CONVERSATION

{history}

CURRENT USER QUESTION

{user_input}

Answer the user's current question using the CareerLens context.
"""


                try:

                    response = llm_invoke(
                        prompt,
                        system=system_prompt,
                    )


                    if (
                        not response
                        or str(response).startswith(
                            "[LLM Error"
                        )
                    ):

                        response = fallback_response(
                            user_input,
                            career_state,
                        )


                except Exception as exc:

                    print(
                        "CAREER ASSISTANT LLM ERROR:",
                        repr(exc),
                    )

                    response = fallback_response(
                        user_input,
                        career_state,
                    )


            # ------------------------------------------------
            # DETERMINISTIC FALLBACK
            # ------------------------------------------------

            else:

                response = fallback_response(
                    user_input,
                    career_state,
                )


            st.markdown(
                response
            )


    st.session_state.chat_messages.append(
        {
            "role": "assistant",
            "content": response,
        }
    )


# ============================================================
# CLEAR CONVERSATION
# ============================================================

st.html('<hr class="cl-divider">')

if st.button(
    "Clear conversation",
    key="clear_career_chat",
):

    if (
        career_state
        and career_state.candidate_profile
    ):

        role = (
            career_state.market_fit.target_role
            if career_state.market_fit
            else career_state.target_role
        )

        reset_message = (
            "Conversation cleared. Your CareerLens profile "
            + (
                f"for **{role}** is still loaded. "
                if role
                else "is still loaded. "
            )
            + "What would you like to know?"
        )

    else:

        reset_message = (
            "Conversation cleared. Run Resume Analyzer "
            "for personalized career guidance."
        )


    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": reset_message,
        }
    ]

    st.rerun()