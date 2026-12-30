
import io
from html import escape
import re
from reportlab.platypus import KeepTogether

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)

def format_markdown_text(text):
    text = escape(text)

    # Bold text
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)

    # Italic text
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)

    # Inline code
    text = re.sub(r"`(.*?)`", r'<font name="Courier">\1</font>', text)

    return text


def add_formatted_summary(story, summary_text, body_style,
                          heading_style, paper_style):

    for line in summary_text.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        # Main Markdown headings
        if line.startswith("# "):
            heading = line[2:].strip()
            story.append(Paragraph(
                format_markdown_text(heading),
                heading_style
            ))

        # Smaller Markdown headings
        elif line.startswith("## ") or line.startswith("### "):
            heading = line.lstrip("#").strip()
            story.append(Paragraph(
                format_markdown_text(heading),
                paper_style
            ))

        # Bullet points
        elif line.startswith("- ") or line.startswith("* "):
            content = format_markdown_text(line[2:].strip())
            story.append(Paragraph(
                "&#8226;&nbsp;&nbsp;" + content,
                body_style
            ))

        # Numbered points
        elif re.match(r"^\d+\.\s", line):
            story.append(Paragraph(
                format_markdown_text(line),
                body_style
            ))

        # Horizontal Markdown divider
        elif line in ("---", "***", "___"):
            story.append(Spacer(1, 8))

        # Normal paragraph
        else:
            story.append(Paragraph(
                format_markdown_text(line),
                body_style
            ))

        story.append(Spacer(1, 4))

def generate_pdf(comparison_df, summary_text):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#243B63"),
        alignment=TA_CENTER,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#243B63"),
        spaceBefore=12,
        spaceAfter=8
    )

    paper_style = ParagraphStyle(
        "PaperHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#304F91"),
        spaceBefore=14,
        spaceAfter=8
    )

    field_style = ParagraphStyle(
        "FieldHeading",
        parent=styles["Heading3"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#243B63"),
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#374151"),
        spaceAfter=6,
        splitLongWords=1
    )

    story = []

    # Report title
    story.append(Paragraph(
        "AI Research Paper Analyst",
        title_style
    ))

    story.append(Paragraph(
        "Research Paper Comparison Report",
        heading_style
    ))

    story.append(Spacer(1, 12))

    # Individual paper details
    story.append(Paragraph(
        "Detailed Paper Analysis",
        heading_style
    ))

    for paper_number, paper_name in enumerate(
        comparison_df.columns, start=1
    ):

        story.append(Paragraph(
            f"Paper {paper_number}: {escape(str(paper_name))}",
            paper_style
        ))

        for field, row in comparison_df.iterrows():

            value = row[paper_name]

            if isinstance(value, (list, tuple)):
                value = ", ".join(str(item) for item in value)

            value = str(value)

            if not value.strip():
                value = "Not mentioned"

            safe_value = escape(value).replace("\n", "<br/>")

            story.append(Paragraph(
                escape(str(field)),
                field_style
            ))

            story.append(Paragraph(
                safe_value,
                body_style
            ))

        story.append(Spacer(1, 12))

    # Comparison summary
    story.append(PageBreak())

    story.append(Paragraph(
        "Comparison Summary",
        title_style
    ))

    story.append(Spacer(1, 12))

    add_formatted_summary(
    story,
    summary_text,
    body_style,
    heading_style,
    paper_style
)

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()
