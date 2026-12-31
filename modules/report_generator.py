from io import BytesIO
from datetime import datetime
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)


NAVY = colors.HexColor("#14243C")
BLUE = colors.HexColor("#2563EB")
LIGHT_BLUE = colors.HexColor("#EAF2FF")
PALE = colors.HexColor("#F4F7FB")
TEXT = colors.HexColor("#243247")
MUTED = colors.HexColor("#64748B")
GREEN = colors.HexColor("#15803D")
RED = colors.HexColor("#B91C1C")
BORDER = colors.HexColor("#D8E1EC")


def _to_dict(value: Any) -> dict:
    """Convert a Pydantic model or dictionary into a dictionary."""
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, dict):
        return value
    return {}


def _value(data: dict, key: str, default=""):
    value = data.get(key, default)
    return default if value is None else value


def _items(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _clean_text(value):
    """Prepare plain text for safe display in a ReportLab Paragraph."""
    from xml.sax.saxutils import escape
    return escape(str(value if value is not None else ""))


def _paragraph(text, style):
    return Paragraph(_clean_text(text).replace("\n", "<br/>"), style)


def _bullet_list(items, styles, empty_text="None identified"):
    items = _items(items)
    if not items:
        return [Paragraph(_clean_text(empty_text), styles["BodySmall"])]
    return [
        Paragraph("• " + _clean_text(item), styles["BodySmall"])
        for item in items
    ]


def _section_heading(title, styles):
    return Paragraph(_clean_text(title), styles["SectionHeading"])


def _make_table(rows, widths, header=True):
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ]
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]))
    table.setStyle(TableStyle(commands))
    return table


def _draw_page(canvas, doc):
    canvas.saveState()
    width, height = A4

    # Slim branded header and footer.
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 7 * mm, width, 7 * mm, stroke=0, fill=1)

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "TalentIQ | Resume Intelligence")
    canvas.drawRightString(width - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf_report(report: Any) -> bytes:
    """
    Build a professionally formatted PDF from an EvaluationReport object
    or its model_dump() dictionary. Returns PDF bytes for Streamlit download.
    """
    report_data = _to_dict(report)
    job = _to_dict(report_data.get("job_information", {}))
    match = _to_dict(report_data.get("match_result", {}))
    recommendations = _items(report_data.get("recommendations", []))

    score = float(_value(match, "overall_match_score", 0) or 0)
    score = max(0.0, min(100.0, score))

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=21 * mm,
        title="TalentIQ Resume Evaluation Report",
        author="TalentIQ",
        subject="Automated resume and job description comparison",
    )

    base = getSampleStyleSheet()
    styles = {
        "Title": ParagraphStyle(
            "TalentIQTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=NAVY,
            alignment=TA_LEFT,
            spaceAfter=4,
        ),
        "Subtitle": ParagraphStyle(
            "TalentIQSubtitle",
            parent=base["Normal"],
            fontSize=9,
            leading=13,
            textColor=MUTED,
            spaceAfter=12,
        ),
        "SectionHeading": ParagraphStyle(
            "TalentIQSection",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=NAVY,
            spaceBefore=13,
            spaceAfter=7,
            keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "TalentIQBody",
            parent=base["BodyText"],
            fontSize=9,
            leading=13,
            textColor=TEXT,
            spaceAfter=5,
        ),
        "BodySmall": ParagraphStyle(
            "TalentIQBodySmall",
            parent=base["BodyText"],
            fontSize=8.5,
            leading=12,
            textColor=TEXT,
            leftIndent=5,
            spaceAfter=3,
        ),
        "SmallMuted": ParagraphStyle(
            "TalentIQMuted",
            parent=base["BodyText"],
            fontSize=8,
            leading=11,
            textColor=MUTED,
            spaceAfter=4,
        ),
        "Score": ParagraphStyle(
            "TalentIQScore",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=27,
            leading=31,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "ScoreLabel": ParagraphStyle(
            "TalentIQScoreLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#DBEAFE"),
            alignment=TA_CENTER,
        ),
        "Cell": ParagraphStyle(
            "TalentIQCell",
            parent=base["BodyText"],
            fontSize=8,
            leading=10,
            textColor=TEXT,
        ),
        "CellWhite": ParagraphStyle(
            "TalentIQCellWhite",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.white,
        ),
    }

    story = []

    # Cover heading and generated date.
    story.append(Paragraph("TalentIQ", styles["Title"]))
    story.append(Paragraph(
        "RESUME INTELLIGENCE • CANDIDATE EVALUATION REPORT",
        styles["Subtitle"],
    ))
    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        styles["SmallMuted"],
    ))

    # Main score panel.
    score_label = (
        "Strong match" if score >= 75
        else "Moderate match" if score >= 50
        else "Low match"
    )
    score_table = Table(
        [[
            Paragraph("OVERALL RESUME MATCH SCORE", styles["ScoreLabel"]),
            Paragraph(f"{score:.1f}%", styles["Score"]),
            Paragraph(_clean_text(score_label), styles["ScoreLabel"]),
        ]],
        colWidths=[doc.width * 0.34, doc.width * 0.32, doc.width * 0.34],
        rowHeights=[25 * mm],
    )
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.8, BLUE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.extend([score_table, Spacer(1, 5 * mm)])

    # Summary.
    story.append(_section_heading("Executive Summary", styles))
    summary = _value(report_data, "summary", "No summary was provided.")
    story.append(Paragraph(_clean_text(summary), styles["Body"]))

    # Job details.
    story.append(_section_heading("Job Description Overview", styles))
    job_title = _value(job, "job_title", "Job title not identified")
    min_exp = _value(job, "minimum_years_experience", "Not specified")
    job_rows = [
        [Paragraph("Job title", styles["CellWhite"]), Paragraph(_clean_text(job_title), styles["Cell"])],
        [Paragraph("Minimum experience", styles["CellWhite"]), Paragraph(
            _clean_text(f"{min_exp} years" if min_exp != "Not specified" else min_exp),
            styles["Cell"]
        )],
    ]
    job_table = Table(job_rows, colWidths=[doc.width * 0.30, doc.width * 0.70])
    job_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), NAVY),
        ("BACKGROUND", (1, 0), (1, -1), PALE),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(job_table)

    # Skill comparison.
    story.append(_section_heading("Skill Match Analysis", styles))
    required_matched = _items(match.get("matched_required_skills", []))
    required_missing = _items(match.get("missing_required_skills", []))
    preferred_matched = _items(match.get("matched_preferred_skills", []))
    preferred_missing = _items(match.get("missing_preferred_skills", []))

    skill_rows = [[
        Paragraph("Category", styles["CellWhite"]),
        Paragraph("Matched", styles["CellWhite"]),
        Paragraph("Not detected", styles["CellWhite"]),
    ]]
    for label, matched, missing in [
        ("Required skills", required_matched, required_missing),
        ("Preferred skills", preferred_matched, preferred_missing),
    ]:
        skill_rows.append([
            Paragraph(_clean_text(label), styles["Cell"]),
            Paragraph(_clean_text(", ".join(map(str, matched)) or "None"), styles["Cell"]),
            Paragraph(_clean_text(", ".join(map(str, missing)) or "None"), styles["Cell"]),
        ])
    story.append(_make_table(
        skill_rows,
        [doc.width * 0.20, doc.width * 0.40, doc.width * 0.40],
    ))

    # Score breakdown.
    story.append(_section_heading("Detailed Score Breakdown", styles))
    breakdown = _items(match.get("score_breakdown", []))
    if breakdown:
        rows = [[
            Paragraph("Category", styles["CellWhite"]),
            Paragraph("Match", styles["CellWhite"]),
            Paragraph("Earned", styles["CellWhite"]),
            Paragraph("Lost", styles["CellWhite"]),
            Paragraph("Explanation", styles["CellWhite"]),
        ]]
        for item in breakdown:
            if not isinstance(item, dict):
                continue
            category_score = item.get("category_score")
            rows.append([
                Paragraph(_clean_text(item.get("category", "Category")), styles["Cell"]),
                Paragraph(
                    "Not scored" if category_score is None else f"{float(category_score):.1f}%",
                    styles["Cell"],
                ),
                Paragraph(f"{float(item.get('earned_contribution', 0) or 0):.2f}", styles["Cell"]),
                Paragraph(f"{float(item.get('points_lost', 0) or 0):.2f}", styles["Cell"]),
                Paragraph(_clean_text(item.get("reason", "") or item.get("status", "")), styles["Cell"]),
            ])
        if len(rows) > 1:
            story.append(_make_table(
                rows,
                [doc.width * 0.17, doc.width * 0.12, doc.width * 0.12, doc.width * 0.10, doc.width * 0.49],
            ))
    else:
        story.append(Paragraph("Detailed score breakdown was not available.", styles["Body"]))

    story.append(Paragraph(
        "Note: Categories marked Not scored are excluded from the overall score; "
        "they should not automatically be interpreted as failed requirements.",
        styles["SmallMuted"],
    ))

    # Experience and qualifications.
    story.append(_section_heading("Experience & Qualification Analysis", styles))
    experience_status = _value(match, "experience_status", "Not available")
    qualification_matches = _items(match.get("qualification_matches", []))
    missing_qualifications = _items(match.get("missing_qualifications", []))
    exp_rows = [
        [Paragraph("Experience status", styles["CellWhite"]), Paragraph(_clean_text(experience_status), styles["Cell"])],
        [Paragraph("Matched qualifications", styles["CellWhite"]), Paragraph(_clean_text(", ".join(map(str, qualification_matches)) or "None identified"), styles["Cell"])],
        [Paragraph("Missing qualifications", styles["CellWhite"]), Paragraph(_clean_text(", ".join(map(str, missing_qualifications)) or "None identified"), styles["Cell"])],
    ]
    exp_table = Table(exp_rows, colWidths=[doc.width * 0.30, doc.width * 0.70])
    exp_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), NAVY),
        ("BACKGROUND", (1, 0), (1, -1), PALE),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(exp_table)

    # Evidence.
    story.append(_section_heading("Resume Evidence", styles))
    evidence = _items(match.get("resume_evidence", []))
    if evidence:
        for index, item in enumerate(evidence, start=1):
            story.append(Paragraph(
                f"<b>Evidence {index}:</b> {_clean_text(item)}",
                styles["BodySmall"],
            ))
    else:
        story.append(Paragraph("No relevant resume evidence was retrieved.", styles["Body"]))

    # Recommendations.
    story.append(_section_heading("Recommendations", styles))
    if recommendations:
        for index, recommendation in enumerate(recommendations, start=1):
            story.append(Paragraph(
                f"<b>{index}.</b> {_clean_text(recommendation)}",
                styles["BodySmall"],
            ))
    else:
        story.append(Paragraph("No additional recommendations were generated.", styles["Body"]))

    # Disclaimer.
    story.append(Spacer(1, 4 * mm))
    disclaimer = (
        "Important: This report is an automated screening aid based on the supplied "
        "resume and job description. It is not a hiring decision. A missing keyword "
        "does not prove that a candidate lacks the underlying skill. Review the "
        "original resume and verify relevant experience before making decisions."
    )
    disclaimer_table = Table(
        [[Paragraph(_clean_text(disclaimer), styles["BodySmall"])]],
        colWidths=[doc.width],
    )
    disclaimer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.6, BLUE),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(disclaimer_table)

    doc.build(story, onFirstPage=_draw_page, onLaterPages=_draw_page)
    return buffer.getvalue()
