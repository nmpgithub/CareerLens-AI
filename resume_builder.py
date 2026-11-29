import streamlit as st
from pypdf import PdfReader


def show_resume_builder():

    # --------------------------------
    # HEADER
    # --------------------------------
    st.markdown("## Build Your ATS-Friendly Resume")

    st.caption(
        "Create a role-targeted resume using your experience, "
        "skills and CareerLens market intelligence."
    )

    st.divider()

    # --------------------------------
    # STEP 1 - TARGET ROLE
    # --------------------------------
    st.markdown("### 1. Choose Your Target Role")

    target_role = st.selectbox(
        "Target Role",
        [
            "Business Analyst",
            "Data Analyst"
        ],
        key="builder_target_role"
    )

    # --------------------------------
    # STEP 2 - STARTING METHOD
    # --------------------------------
    st.markdown("### 2. How would you like to start?")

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

    # --------------------------------
    # BUILD FROM SCRATCH
    # --------------------------------
    else:

        st.info(
            "You will enter your education, experience, projects, "
            "skills and certifications in the next step."
        )

    # --------------------------------
    # CONTINUE BUTTON
    # --------------------------------
    continue_builder = st.button(
        "Continue to Resume Builder →",
        type="primary",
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

        st.divider()

        st.markdown("## 3. Choose Your Resume Template")

        st.caption(
            "Choose an ATS-friendly design for your "
            "role-targeted resume."
        )

        template = st.radio(
            "Resume Format",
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
        if template == "Classic ATS":

            st.info(
                "Classic ATS — Clean single-column layout designed "
                "for maximum ATS readability and corporate roles."
            )

        elif template == "Modern Professional":

            st.info(
                "Modern Professional — Clean contemporary layout "
                "ideal for analytics, technology and business roles."
            )

        elif template == "Executive Minimal":

            st.info(
                "Executive Minimal — Premium minimal design with "
                "strong emphasis on experience and achievements."
            )

        elif template == "Early Career":

            st.info(
                "Early Career — Designed for students and early-career "
                "professionals with emphasis on skills, projects and education."
            )

        # --------------------------------
        # SELECT TEMPLATE BUTTON
        # --------------------------------
        select_template = st.button(
            "Use This Template →",
            type="primary",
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

        st.divider()

        st.markdown("## 4. Resume Content")

        selected_role = target_role

        selected_template = st.session_state.get(
            "selected_template",
            "Resume Template"
        )

        st.write(
            f"**Target Role:** {selected_role}"
        )

        st.write(
            f"**Selected Template:** {selected_template}"
        )

        st.info(
            "Next, CareerLens will use your resume information "
            "and target-role market intelligence to prepare your "
            "role-specific ATS-friendly resume."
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

            st.markdown("### Review Your Resume Information")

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
                "Generate My Targeted Resume →",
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