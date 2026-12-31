
import streamlit as st
import tempfile
import json
import html
from pathlib import Path

from modules.evaluation_agent import evaluate_resume
from modules.report_generator import generate_pdf_report
# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="TalentIQ | Resume Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>

/* Hide sidebar and its navigation toggle */
[data-testid="stSidebar"] {
    display: none;
}

[data-testid="collapsedControl"] {
    display: none;
}

/* Main background */
.stApp {
    background:
        radial-gradient(circle at 90% 0%, rgba(37,99,235,.15), transparent 28%),
        radial-gradient(circle at 0% 70%, rgba(8,145,178,.09), transparent 30%),
        #0b1220;
    color: #e5e7eb;
}

.block-container {
    max-width: 1350px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3, h4 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1;
}

/* Header */
.brand {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -.7px;
    color: #f8fafc;
}

.brand span {
    color: #60a5fa;
}

.brand-subtitle {
    color: #94a3b8;
    font-size: 13px;
    margin-top: 5px;
}

.quote-box {
    margin-top: 25px;
    padding: 23px 27px;
    border-radius: 15px;
    background: linear-gradient(110deg, #172b50, #12334a);
    border: 1px solid rgba(96,165,250,.25);
}

.quote-text {
    font-size: 19px;
    color: #eff6ff;
    font-weight: 600;
    line-height: 1.5;
}

.quote-sub {
    color: #93c5fd;
    font-size: 12px;
    margin-top: 9px;
}

/* Section titles */
.section-title {
    font-size: 21px;
    font-weight: 750;
    color: #f8fafc;
    margin: 28px 0 7px 0;
}

.section-description {
    color: #94a3b8;
    font-size: 13px;
    margin-bottom: 20px;
}

/* Panels */
.panel {
    background: linear-gradient(145deg, #172338, #111c30);
    border: 1px solid #293a54;
    border-radius: 16px;
    padding: 23px;
    margin-bottom: 16px;
}

.panel-heading {
    color: #bfdbfe;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 12px;
}

.panel-description {
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.6;
}

/* Score panel */
.score-panel {
    background:
        radial-gradient(circle at 85% 20%, rgba(59,130,246,.2), transparent 35%),
        linear-gradient(130deg, #172b50, #14243c);
    border: 1px solid rgba(96,165,250,.3);
    border-radius: 20px;
    padding: 28px;
    margin: 20px 0;
}

.score-number {
    color: #ffffff;
    font-size: 58px;
    font-weight: 850;
    letter-spacing: -2px;
}

.score-label {
    color: #93c5fd;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
}

.score-description {
    color: #cbd5e1;
    font-size: 13px;
    line-height: 1.7;
}

/* Metric cards */
.metric-card {
    background: #142137;
    border: 1px solid #293a54;
    border-radius: 13px;
    padding: 18px;
    min-height: 115px;
}

.metric-title {
    color: #94a3b8;
    font-size: 12px;
    font-weight: 600;
}

.metric-value {
    color: #f8fafc;
    font-size: 27px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-note {
    color: #94a3b8;
    font-size: 11px;
    margin-top: 5px;
}

/* Skill tags */
.skill-tag {
    display: inline-block;
    padding: 7px 11px;
    border-radius: 7px;
    margin: 4px 4px 4px 0;
    font-size: 12px;
    font-weight: 600;
}

.matched {
    color: #6ee7b7;
    background: rgba(16,185,129,.12);
    border: 1px solid rgba(16,185,129,.25);
}

.missing {
    color: #fca5a5;
    background: rgba(239,68,68,.12);
    border: 1px solid rgba(239,68,68,.25);
}

.neutral {
    color: #93c5fd;
    background: rgba(59,130,246,.12);
    border: 1px solid rgba(59,130,246,.25);
}

/* Recommendation */
.recommendation {
    background: #172a46;
    border: 1px solid #29466c;
    border-left: 4px solid #60a5fa;
    border-radius: 9px;
    padding: 15px;
    margin: 10px 0;
    color: #dbeafe;
    font-size: 13px;
    line-height: 1.6;
}

.gap-card {
    background: rgba(127,29,29,.12);
    border: 1px solid rgba(248,113,113,.22);
    border-radius: 10px;
    padding: 15px;
    margin: 9px 0;
    color: #fecaca;
    font-size: 13px;
    line-height: 1.6;
}

/* Inputs */
.stTextArea textarea {
    background: #101b2d !important;
    color: #f8fafc !important;
    border: 1px solid #354660 !important;
    border-radius: 11px !important;
}

[data-testid="stFileUploader"] {
    background: #101b2d;
    border: 1px dashed #526783;
    border-radius: 12px;
    padding: 12px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(100deg, #2563eb, #0891b2);
    color: white !important;
    border: none;
    border-radius: 10px;
    min-height: 47px;
    font-weight: 700;
}

.stButton > button:hover {
    background: linear-gradient(100deg, #1d4ed8, #0e7490);
    border: none;
}

.stDownloadButton > button {
    background: #172b50;
    color: #bfdbfe !important;
    border: 1px solid #385b88;
    border-radius: 9px;
    min-height: 42px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #142137;
    border: 1px solid #293a54;
    border-radius: 10px;
}

/* Footer */
.footer {
    text-align: center;
    padding: 30px 0 5px;
    color: #64748b;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def safe(value):
    return html.escape(str(value))


def show_metric(title, value, note):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">{safe(title)}</div>
        <div class="metric-value">{safe(value)}</div>
        <div class="metric-note">{safe(note)}</div>
    </div>
    """, unsafe_allow_html=True)


def show_skills(skills, style):
    if not skills:
        st.caption("None identified.")
        return

    tags = ""

    for skill in skills:
        tags += (
            f'<span class="skill-tag {style}">'
            f'{safe(skill)}</span>'
        )

    st.markdown(tags, unsafe_allow_html=True)


def show_gap(title, explanation):
    st.markdown(f"""
    <div class="gap-card">
        <b>{safe(title)}</b><br>
        {safe(explanation)}
    </div>
    """, unsafe_allow_html=True)
def show_skill_evidence(skill_evidence):
    """
    Display skill evidence returned by the evaluation engine.
    Supports dictionaries, lists, and text values.
    """

    if not skill_evidence:
        st.info(
            "Skill-level evidence is not available from the "
            "evaluation engine. See the retrieved resume sections below."
        )
        return

    if isinstance(skill_evidence, dict):

        for skill, evidence in skill_evidence.items():

            with st.expander(f"🔎 {skill}"):

                if isinstance(evidence, dict):

                    for section, details in evidence.items():
                        st.markdown(f"**{section}**")

                        if isinstance(details, list):
                            for item in details:
                                st.write(f"• {item}")
                        else:
                            st.write(details)

                elif isinstance(evidence, list):

                    for item in evidence:
                        st.write(f"• {item}")

                else:
                    st.write(evidence)

    elif isinstance(skill_evidence, list):

        for index, evidence in enumerate(skill_evidence, start=1):

            with st.expander(f"Evidence {index}"):
                st.write(evidence)

    else:
        st.write(skill_evidence)


def experience_is_met(status):
    """Support the current matching-engine status and older wording."""
    return str(status).strip().lower() in {
        "requirement met",
        "meets required experience",
    }


def experience_needs_review(status):
    """Do not treat an unspecified JD experience requirement as a gap."""
    normalized = str(status).strip().lower()
    return normalized not in {
        "requirement met",
        "meets required experience",
        "not specified",
    }


# =========================================================
# BRAND HEADER
# =========================================================

header_left, header_right = st.columns([3, 1])

with header_left:
    st.markdown("""
    <div class="brand">🎯 Talent<span>IQ</span></div>
    <div class="brand-subtitle">
        AI-powered Resume Screening & Job Matching Platform
    </div>
    """, unsafe_allow_html=True)

with header_right:
    st.markdown("""
    <div style="text-align:right;padding-top:12px;">
        <span style="
            background:#142d4e;
            color:#93c5fd;
            padding:8px 13px;
            border-radius:20px;
            font-size:11px;
            font-weight:700;">
            AI RESUME ANALYTICS
        </span>
    </div>
    """, unsafe_allow_html=True)


st.markdown("""
<div class="quote-box">
    <div class="quote-text">
        "The right opportunity begins with understanding
        the right skills."
    </div>
    <div class="quote-sub">
        INTELLIGENT RESUME ANALYSIS • SKILL GAP DETECTION • JOB MATCHING
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# INPUT SECTION
# =========================================================

st.markdown("""
<div class="section-title">Candidate Evaluation</div>
<div class="section-description">
Upload a resume and enter the target job description
to analyze candidate suitability.
</div>
""", unsafe_allow_html=True)


resume_col, jd_col = st.columns([0.9, 1.1], gap="large")

with resume_col:

    st.markdown("### 📄 Resume Upload")

    uploaded_file = st.file_uploader(
        "Upload candidate resume",
        type=["pdf"],
        help="Upload a readable, text-based PDF."
    )

    if uploaded_file:

        st.success("Resume uploaded successfully")

        st.caption(
            f"File: {uploaded_file.name} | "
            f"Size: {uploaded_file.size / 1024:.1f} KB"
        )

    st.markdown("""
    <div class="panel">
        <div class="panel-heading">Resume checklist</div>
        <div class="panel-description">
            ✓ PDF format<br>
            ✓ Readable text content<br>
            ✓ Skills and technical experience<br>
            ✓ Educational qualifications<br>
            ✓ Projects and work experience
        </div>
    </div>
    """, unsafe_allow_html=True)


with jd_col:

    st.markdown("### 📋 Job Description")

    jd_text = st.text_area(
        "Job description",
        height=255,
        placeholder=(
            "Paste the complete job description here...\n\n"
            "Include job title, required skills, preferred skills, "
            "experience, qualifications and responsibilities."
        ),
        label_visibility="collapsed"
    )


st.markdown("")

_, button_col, _ = st.columns([1, 2, 1])

with button_col:

    evaluate_button = st.button(
        "🚀 Analyse Resume & Generate Report",
        use_container_width=True
    )


# =========================================================
# EVALUATE RESUME
# =========================================================

if evaluate_button:
    st.session_state.pop("evaluation_report", None)

    if uploaded_file is None:
        st.error("Please upload a resume PDF.")

    elif not jd_text.strip():
        st.error("Please enter a job description.")

    else:

        try:

            with st.spinner(
                "AI is extracting skills and evaluating the candidate..."
            ):

                with tempfile.TemporaryDirectory() as temp_dir:

                    resume_path = Path(temp_dir) / "candidate_resume.pdf"

                    resume_path.write_bytes(
                        uploaded_file.getvalue()
                    )

                    report = evaluate_resume(
                        resume_pdf_path=str(resume_path),
                        jd_text=jd_text
                    )

            st.session_state["evaluation_report"] = report
            st.success("Candidate evaluation completed!")

        except Exception as error:

            st.error("Resume evaluation failed.")
            st.exception(error)


# =========================================================
# RESULTS
# =========================================================

if "evaluation_report" in st.session_state:

    report = st.session_state["evaluation_report"]

    job = report.job_information
    match = report.match_result

    score = float(match.overall_match_score)

    st.divider()

    st.markdown("""
    <div class="section-title">Candidate Analysis Report</div>
    <div class="section-description">
        Detailed comparison of resume information against
        the job description requirements.
    </div>
    """, unsafe_allow_html=True)


    # -----------------------------------------------------
    # OVERALL SCORE
    # -----------------------------------------------------

    if score >= 75:
        score_status = "Strong match"
        score_message = (
            "The resume demonstrates a strong match with "
            "the evaluated job requirements."
        )
    elif score >= 50:
        score_status = "Moderate match"
        score_message = (
            "The resume meets some requirements, but certain "
            "skills or qualifications need further attention."
        )
    else:
        score_status = "Low match"
        score_message = (
            "Several evaluated requirements are not demonstrated "
            "clearly in the resume."
        )

    st.markdown(f"""
    <div class="score-panel">
        <div class="score-label">OVERALL RESUME MATCH SCORE</div>
        <div class="score-number">{score:.1f}%</div>
        <div style="color:#93c5fd;font-size:15px;font-weight:700;">
            {score_status}
        </div>
        <br>
        <div class="score-description">
            {score_message}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(max(0.0, min(1.0, score / 100)))


    # -----------------------------------------------------
    # JOB INFORMATION
    # -----------------------------------------------------

    st.markdown("### 💼 Job Information")

    st.markdown(f"""
    <div class="panel">
        <div class="panel-heading">
            {safe(job.job_title)}
        </div>
        <div class="panel-description">
            Minimum experience:
            {safe(job.minimum_years_experience
                  if job.minimum_years_experience is not None
                  else "Not specified")} years
        </div>
    </div>
    """, unsafe_allow_html=True)


    # -----------------------------------------------------
    # SUMMARY METRICS
    # -----------------------------------------------------

    st.markdown("### 📊 Matching Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        show_metric(
            "Required Skills",
            f"{len(match.matched_required_skills)}/{len(job.required_skills)}",
            "Matched skills"
        )

    with c2:
        show_metric(
            "Preferred Skills",
            f"{len(match.matched_preferred_skills)}/{len(job.preferred_skills)}",
            "Matched skills"
        )

    with c3:
        show_metric(
            "Experience",
            "Met" if experience_is_met(match.experience_status)
            else "N/A" if str(match.experience_status).strip().lower() == "not specified"
            else "Review",
            match.experience_status
        )

    with c4:
        show_metric(
            "Qualifications",
            str(len(match.qualification_matches)),
            "Matching qualifications"
        )


    # -----------------------------------------------------
    # DETAILED SCORE BREAKDOWN
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 📊 Detailed Score Breakdown")

    st.caption(
        "See how each evaluation category contributes to the final score, "
        "how many points were earned, and where points were lost."
    )

    breakdown = getattr(match, "score_breakdown", []) or []

    if not breakdown:
        st.info(
            "A detailed score breakdown is not available. "
            "Make sure modules/matching_engine.py returns score_breakdown "
            "and models/schemas.py includes the score_breakdown field."
        )
    else:
        for item in breakdown:
            category = item.get("category", "Evaluation category")
            category_score = item.get("category_score")
            possible = float(item.get("possible_contribution", 0) or 0)
            earned = float(item.get("earned_contribution", 0) or 0)
            lost = float(item.get("points_lost", 0) or 0)
            reason = item.get("reason", "")
            status = item.get("status", "")

            st.markdown(f"#### {safe(category)}")

            if category_score is None:
                st.warning(
                    f"{category} was not scored. {reason}"
                )
                continue

            score_value = max(0.0, min(100.0, float(category_score)))

            score_col1, score_col2, score_col3 = st.columns(3)

            with score_col1:
                show_metric(
                    "Category Match",
                    f"{score_value:.1f}%",
                    status or "Category-level performance"
                )

            with score_col2:
                show_metric(
                    "Points Earned",
                    f"{earned:.2f}",
                    f"Out of {possible:.2f} available points"
                )

            with score_col3:
                show_metric(
                    "Points Lost",
                    f"{lost:.2f}",
                    "Unmatched contribution"
                )

            st.progress(score_value / 100)
            if reason:
                st.caption(reason)

    st.info(
        "Points are calculated using the categories that could be evaluated. "
        "A category marked 'Not scored' is excluded from the overall score; "
        "it does not automatically mean the candidate failed that requirement."
    )


    # -----------------------------------------------------
    # WHY SCORE DECREASED
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 🔍 Why Did the Match Score Decrease?")

    st.caption(
        "The following gaps explain which evaluated requirements "
        "were not found or demonstrated clearly in the resume."
    )

    gap_count = 0

    if match.missing_required_skills:

        gap_count += len(match.missing_required_skills)

        show_gap(
            "1. Missing required skills",
            "The following job requirements were not detected "
            "in the resume: "
            + ", ".join(match.missing_required_skills)
            + "."
        )

    if match.missing_preferred_skills:

        gap_count += len(match.missing_preferred_skills)

        show_gap(
            "2. Missing preferred skills",
            "These additional skills were not detected: "
            + ", ".join(match.missing_preferred_skills)
            + ". Preferred skills may improve alignment "
              "but are not the same as mandatory requirements."
        )

    if experience_needs_review(match.experience_status):

        gap_count += 1

        show_gap(
            "3. Experience requirement",
            "Experience evaluation: " + match.experience_status
            + ". Make sure the resume clearly states relevant "
              "experience duration and dates."
        )

    if match.missing_qualifications:

        gap_count += len(match.missing_qualifications)

        show_gap(
            "4. Qualification gaps",
            "The following qualifications were not matched: "
            + ", ".join(match.missing_qualifications)
            + "."
        )

    if gap_count == 0:

        st.success(
            "No gaps were identified in the evaluated matching categories."
        )


    # -----------------------------------------------------
    # SKILL COMPARISON
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 🧠 Detailed Skill Comparison")

    required_tab, preferred_tab = st.tabs(
        ["Required Skills", "Preferred Skills"]
    )

    with required_tab:

        matched_col, missing_col = st.columns(2)

        with matched_col:
            st.markdown("#### ✓ Matched")
            show_skills(
                match.matched_required_skills,
                "matched"
            )

        with missing_col:
            st.markdown("#### ✕ Not detected")
            show_skills(
                match.missing_required_skills,
                "missing"
            )

    with preferred_tab:

        matched_col, missing_col = st.columns(2)

        with matched_col:
            st.markdown("#### ✓ Matched")
            show_skills(
                match.matched_preferred_skills,
                "neutral"
            )

        with missing_col:
            st.markdown("#### ✕ Not detected")
            show_skills(
                match.missing_preferred_skills,
                "missing"
            )


    # -----------------------------------------------------
    # WHAT TO ADD TO RESUME
    # -----------------------------------------------------

    st.divider()

    st.markdown("### ✍️ What Should Be Added to the Resume?")

    st.caption(
        "Use these suggestions to improve how relevant experience "
        "and skills are represented. Only include skills and "
        "experience the candidate genuinely has."
    )

    if match.missing_required_skills:

        st.markdown("#### Required skills to address")

        for skill in match.missing_required_skills:

            st.markdown(f"""
            <div class="recommendation">
                <b>{safe(skill)}</b><br>
                If you have practical experience with {safe(skill)},
                include it in your technical skills and describe
                a relevant project or work example.
            </div>
            """, unsafe_allow_html=True)

    if match.missing_preferred_skills:

        st.markdown("#### Preferred skills to address")

        for skill in match.missing_preferred_skills:

            st.markdown(f"""
            <div class="recommendation">
                <b>{safe(skill)}</b><br>
                If applicable, mention your experience with
                {safe(skill)} in your projects or professional
                experience.
            </div>
            """, unsafe_allow_html=True)

    if experience_needs_review(match.experience_status):

        st.markdown("""
        <div class="recommendation">
            <b>Experience section</b><br>
            Clearly mention employment dates, internships,
            relevant project duration and total experience.
            Do not claim experience that you do not have.
        </div>
        """, unsafe_allow_html=True)

    elif str(match.experience_status).strip().lower() == "not specified":

        st.caption(
            "The job description does not state a minimum experience "
            "requirement, so experience was not treated as a scoring gap."
        )

    if match.missing_qualifications:

        st.markdown("""
        <div class="recommendation">
            <b>Education and qualifications</b><br>
            Clearly list your degree, specialization,
            institution and relevant certifications,
            where applicable.
        </div>
        """, unsafe_allow_html=True)

    if gap_count == 0:

        st.info(
            "No specific gaps were detected. Continue improving "
            "the resume with measurable project outcomes and "
            "clear descriptions of responsibilities."
        )


    # -----------------------------------------------------
    # EXPERIENCE AND QUALIFICATIONS
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 🎓 Experience & Qualification Analysis")

    exp_col, qual_col = st.columns(2)

    with exp_col:

        st.markdown("""
        <div class="panel">
            <div class="panel-heading">Experience status</div>
        """, unsafe_allow_html=True)

        st.write(match.experience_status)

        st.markdown("</div>", unsafe_allow_html=True)

    with qual_col:

        st.markdown("""
        <div class="panel">
            <div class="panel-heading">Matched qualifications</div>
        </div>
        """, unsafe_allow_html=True)

        if match.qualification_matches:
            for item in match.qualification_matches:
                st.write("✓ " + item)
        else:
            st.caption("No matching qualifications identified.")

        st.markdown("**Missing qualifications**")

        if match.missing_qualifications:
            for item in match.missing_qualifications:
                st.write("✕ " + item)
        else:
            st.caption("No missing qualifications identified.")


    # -----------------------------------------------------
    # RESUME EVIDENCE
    # -----------------------------------------------------
        # -----------------------------------------------------
    # SKILL-LEVEL RESUME EVIDENCE
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 🔎 Skill-Level Resume Evidence")

    st.caption(
        "Review the evidence associated with detected skills. "
        "Evidence indicates where relevant information was found; "
        "it does not independently verify proficiency."
    )

    # Support evidence stored on either the match or report object.
    skill_evidence = getattr(match, "skill_evidence", None)

    if skill_evidence is None:
        skill_evidence = getattr(report, "skill_evidence", None)

    show_skill_evidence(skill_evidence)


    # -----------------------------------------------------
    # RETRIEVED RESUME SECTIONS
    # -----------------------------------------------------

    st.markdown("### 📄 Retrieved Resume Sections")

    st.caption(
        "Relevant resume text retrieved by the FAISS vector search component."
    )

    if match.resume_evidence:

        for index, evidence in enumerate(
            match.resume_evidence,
            start=1
        ):

            with st.expander(f"Retrieved section {index}"):

                st.write(evidence)

    else:

        st.info("No relevant resume sections were retrieved.")


    # -----------------------------------------------------
    # RECOMMENDATIONS
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 💡 Evaluation Recommendations")

    for index, recommendation in enumerate(
        report.recommendations,
        start=1
    ):

        st.markdown(f"""
        <div class="recommendation">
            <b>Recommendation {index}</b><br>
            {safe(recommendation)}
        </div>
        """, unsafe_allow_html=True)


    # -----------------------------------------------------
    # FINAL SUMMARY
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 📝 Final Evaluation Summary")

    st.markdown(f"""
    <div class="panel">
        <div class="panel-description"
             style="font-size:14px;color:#e2e8f0;">
            {safe(report.summary)}
        </div>
    </div>
    """, unsafe_allow_html=True)


    # -----------------------------------------------------
    # DOWNLOAD REPORT
    # -----------------------------------------------------
    
       # -----------------------------------------------------
    # DOWNLOAD PROFESSIONAL PDF REPORT
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 📄 Download Your Evaluation Report")

    try:
        pdf_report = generate_pdf_report(report)

        st.download_button(
            label="⬇ Download Professional PDF Report",
            data=pdf_report,
            file_name="TalentIQ_Resume_Evaluation.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as error:
        st.error("Unable to generate the PDF report.")
        st.exception(error)

    st.caption(
        "Note: The score is an automated screening indicator, "
        "not a final hiring decision. Missing keywords do not "
        "prove a candidate lacks the underlying skill."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    <hr>
    <b style="color:#94a3b8;">TalentIQ</b><br>
    Intelligent Resume Screening & Job Matching<br><br>
    AI-powered analysis for smarter candidate evaluation.
</div>
""", unsafe_allow_html=True)
