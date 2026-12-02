import streamlit as st
from html import escape
from pypdf import PdfReader

from core.ui_components import page_header, section_header


def _divider():
    st.html('<hr class="cl-divider">')


def _template_card(name, description):
    st.html(
        '<div class="cl-card">'
        f'<div class="cl-card-title">{escape(name)}</div>'
        f'<div class="cl-card-body">{escape(description)}</div>'
        '</div>'
    )


def show_resume_builder():

    # --------------------------------
    # HEADER
    # --------------------------------
    page_header(
        "Build Resume",
        "Build an ATS-friendly resume for your target role from your experience, "
        "skills and CareerLens market intelligence.",
    )

    # --------------------------------
    # STEP 1 - TARGET ROLE
    # --------------------------------
    section_header("", "1. Choose your target role")

    target_role = st.selectbox(
        "Target role",
        [
            "Business Analyst",
            "Data Analyst"
        ],
        key="builder_target_role"
    )

    # --------------------------------
    # STEP 2 - STARTING METHOD
    # --------------------------------
    _divider()

    section_header("", "2. How would you like to start?")

    start_method = st.radio(
        "Choose an option",
        [
            "Upload my existing resume",
            "Build my resume from scratch"
        ],
        horizontal=True,
        key="builder_start_method"
    )

    uploaded_resume = None

    # --------------------------------
    # EXISTING RESUME
    # --------------------------------
    if start_method == "Upload my existing resume":

        uploaded_resume = st.file_uploader(
            "Upload your current resume (PDF)",
            type=["pdf"],
            key="builder_resume"
        )

        # Presentation only: once step 3 is on screen, its button leads.
        step_three_open = uploaded_resume is not None

    # --------------------------------
    # BUILD FROM SCRATCH
    # --------------------------------
    else:

        st.html(
            '<div class="cl-text cl-muted">'
            "You will enter your education, experience, projects, "
            "skills and certifications in the next step."
            "</div>"
        )

        step_three_open = True

    # --------------------------------
    # CONTINUE BUTTON
    # --------------------------------
    continue_builder = st.button(
        "Continue to resume builder",
        type="secondary" if step_three_open else "primary",
        key="continue_resume_builder"
    )

    if continue_builder:

        # Check resume upload
        if (
            start_method == "Upload my existing resume"
            and uploaded_resume is None
        ):
            st.warning(
                "Please upload your existing resume first."
            )

        else:

            # Save user selections
            st.session_state["builder_role"] = target_role
            st.session_state["builder_method"] = start_method
            st.session_state["show_templates"] = True

            # Extract uploaded resume text
            if (
                start_method == "Upload my existing resume"
                and uploaded_resume is not None
            ):

                try:

                    reader = PdfReader(uploaded_resume)

                    resume_text = ""

                    for page in reader.pages:

                        text = page.extract_text()

                        if text:
                            resume_text += text + "\n"

                    st.session_state["builder_resume_text"] = resume_text

                except Exception:

                    st.session_state["builder_resume_text"] = ""

                    st.warning(
                        "The resume was uploaded, but some text "
                        "could not be extracted."
                    )

            st.success(
                f"Ready to build your {target_role} resume."
            )

    # --------------------------------
    # STEP 3 - TEMPLATE SELECTION
    # --------------------------------
    if uploaded_resume is not None or start_method == "Build my resume from scratch":

        _divider()

        section_header(
            "",
            "3. Choose your resume template",
            "Choose an ATS-friendly design for your role-targeted resume.",
        )

        pick_col, desc_col = st.columns([1, 2])

        with pick_col:

            template = st.radio(
                "Resume format",
                [
                    "Classic ATS",
                    "Modern Professional",
                    "Executive Minimal",
                    "Early Career"
                ],
                key="resume_template"
            )

        # Save selected template
        st.session_state["selected_template"] = template

        # --------------------------------
        # TEMPLATE DESCRIPTIONS
        # --------------------------------
        with desc_col:

            if template == "Classic ATS":

                _template_card(
                    "Classic ATS",
                    "Clean single-column layout designed "
                    "for maximum ATS readability and corporate roles.",
                )

            elif template == "Modern Professional":

                _template_card(
                    "Modern Professional",
                    "Clean contemporary layout "
                    "ideal for analytics, technology and business roles.",
                )

            elif template == "Executive Minimal":

                _template_card(
                    "Executive Minimal",
                    "Premium minimal design with "
                    "strong emphasis on experience and achievements.",
                )

            elif template == "Early Career":

                _template_card(
                    "Early Career",
                    "Designed for students and early-career "
                    "professionals with emphasis on skills, projects and education.",
                )

        # --------------------------------
        # SELECT TEMPLATE BUTTON
        # --------------------------------
        # Once a template is confirmed, "Generate my targeted resume"
        # below becomes the page's main action.
        select_template = st.button(
            "Use this template",
            type=(
                "secondary"
                if st.session_state.get("template_confirmed", False)
                else "primary"
            ),
            key="select_resume_template"
        )

        if select_template:

            st.session_state["template_confirmed"] = True

            st.success(
                f"{template} selected for your "
                f"{target_role} resume."
            )

    # --------------------------------
    # STEP 4 - NEXT STAGE PLACEHOLDER
    # --------------------------------
    if st.session_state.get("template_confirmed", False):

        _divider()

        section_header("", "4. Resume content")

        selected_role = target_role

        selected_template = st.session_state.get(
            "selected_template",
            "Resume Template"
        )

        st.html(
            '<div class="cl-card cl-measure">'
            '<table class="cl-kv">'
            f'<tr><td>Target role</td><td>{escape(str(selected_role))}</td></tr>'
            f'<tr><td>Selected template</td><td>{escape(str(selected_template))}</td></tr>'
            '</table>'
            '<div class="cl-note">'
            "Next, CareerLens will use your resume information "
            "and target-role market intelligence to prepare your "
            "role-specific ATS-friendly resume."
            '</div>'
            '</div>'
        )

        # --------------------------------
        # EXTRACTED RESUME CONTENT
        # --------------------------------
        resume_text = ""

        if uploaded_resume is not None:

            try:
                uploaded_resume.seek(0)
                reader = PdfReader(uploaded_resume)

                for page in reader.pages:
                    text = page.extract_text()

                    if text:
                        resume_text += text + "\n"

            except Exception as e:
                st.error(f"Could not read resume: {e}")
        if resume_text:

            st.markdown("**Review your resume information**")

            st.caption(
                "CareerLens extracted the information below from your uploaded "
                "resume. Review or edit it before generating your new resume."
            )

            edited_resume_text = st.text_area(
                "Extracted Resume Content",
                value=resume_text,
                height=350,
                key="edited_resume_content"
            )

            st.session_state["final_resume_content"] = edited_resume_text

            generate_resume = st.button(
                "Generate my targeted resume",
                type="primary",
                key="generate_targeted_resume"
            )

            if generate_resume:

                st.session_state["generate_resume"] = True

                st.success(
                    f"Preparing your {selected_role} resume "
                    f"using the {selected_template} template."
                )

        else:

            st.warning(
                "Resume text could not be found. Please upload your resume "
                "again or choose Build my resume from scratch."
            )