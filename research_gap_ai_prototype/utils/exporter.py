from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from xml.sax.saxutils import escape


STAGE_TITLES = {
    "stage1": "1. Individual Paper Analysis",
    "stage2": "2. Common Theme Identification",
    "stage3": "3. Research Gap Identification",
    "stage4": "4. Independent Evidence Audit",
}


def make_docx(topic, paper_names, results):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    title = doc.add_heading("AI-Based Research Gap Identification Report", 0)
    title.runs[0].font.color.rgb = RGBColor(31, 78, 121)

    doc.add_paragraph(f"Research Topic: {topic}")
    doc.add_paragraph("Student: Om Sawant | Roll Number: 150096725194")
    doc.add_paragraph("Cohort: Jeff Bezos | Subject: AI Tools and Prompt Engineering")
    doc.add_heading("Uploaded Research Papers", level=1)
    for name in paper_names:
        doc.add_paragraph(name, style="List Bullet")

    doc.add_paragraph(
        "Method: Four-stage prompt chain using the Gemini API. "
        "This report is AI-assisted and requires human verification."
    )

    for key, heading in STAGE_TITLES.items():
        doc.add_heading(heading, level=1)
        text = results.get(key, "No output recorded.")
        for block in text.split("\n\n"):
            if block.strip():
                doc.add_paragraph(block.strip())

    doc.add_heading("Important Limitations", level=1)
    doc.add_paragraph(
        "The prototype checks candidate claims against the extracted text of the uploaded papers. "
        "It does not establish global novelty. Gaps marked as requiring external literature search "
        "must be checked using additional scholarly sources."
    )

    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output.getvalue()


def make_pdf(topic, paper_names, results):
    output = BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=18*mm, bottomMargin=18*mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SmallBody", parent=styles["BodyText"],
        fontName="Helvetica", fontSize=8.5, leading=12,
        spaceAfter=6
    ))
    story = [
        Paragraph("AI-Based Research Gap Identification Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"<b>Research Topic:</b> {escape(topic)}", styles["BodyText"]),
        Paragraph("<b>Student:</b> Om Sawant | <b>Roll:</b> 150096725194", styles["BodyText"]),
        Paragraph("<b>Cohort:</b> Jeff Bezos | <b>Subject:</b> AI Tools and Prompt Engineering", styles["BodyText"]),
        Spacer(1, 8),
        Paragraph("Uploaded Research Papers", styles["Heading1"]),
    ]
    for name in paper_names:
        story.append(Paragraph("• " + escape(name), styles["SmallBody"]))

    for key, heading in STAGE_TITLES.items():
        story.append(Paragraph(escape(heading), styles["Heading1"]))
        raw = results.get(key, "No output recorded.")
        for block in raw.split("\n\n"):
            cleaned = escape(block.strip()).replace("\n", "<br/>")
            if cleaned:
                story.append(Paragraph(cleaned, styles["SmallBody"]))

    story.append(Paragraph("Important Limitations", styles["Heading1"]))
    story.append(Paragraph(
        "This prototype checks claims against uploaded paper text only. "
        "It does not establish global novelty; additional scholarly literature review is required.",
        styles["SmallBody"]
    ))
    doc.build(story)
    output.seek(0)
    return output.getvalue()
