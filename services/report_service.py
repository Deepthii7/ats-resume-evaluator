"""
report_service.py
=================
Generates professional PDF reports using ReportLab.

The PDF report includes:
- Header with ATS branding
- Score summary (TF-IDF, SBERT, Final ATS Score)
- Score meter visualization
- Matched skills table
- Missing skills list
- Personalized recommendations
- Footer with timestamp
"""

import os
import uuid
from datetime import datetime


def generate_pdf_report(result_data: dict) -> str:
    """
    Generate a PDF report for a single resume analysis result.

    Args:
        result_data: Dictionary containing analysis results

    Returns:
        Path to the generated PDF file
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table,
            TableStyle, HRFlowable
        )
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        # ── Setup output path ──────────────────────────────────
        reports_dir = "uploads"
        os.makedirs(reports_dir, exist_ok=True)
        report_filename = f"ATS_Report_{uuid.uuid4().hex[:8]}.pdf"
        report_path = os.path.join(reports_dir, report_filename)

        # ── Document setup ─────────────────────────────────────
        doc = SimpleDocTemplate(
            report_path,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm
        )

        # ── Color Palette ──────────────────────────────────────
        STEEL_BLUE = colors.HexColor("#4682B4")
        LIGHT_BLUE = colors.HexColor("#5B8FB9")
        DARK_GRAY = colors.HexColor("#2C3E50")
        LIGHT_GRAY = colors.HexColor("#ECF0F1")
        GREEN = colors.HexColor("#27AE60")
        RED = colors.HexColor("#E74C3C")
        ORANGE = colors.HexColor("#E67E22")
        WHITE = colors.white

        # ── Styles ─────────────────────────────────────────────
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "Title",
            fontSize=22,
            textColor=WHITE,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            "Subtitle",
            fontSize=11,
            textColor=colors.HexColor("#BDC3C7"),
            alignment=TA_CENTER,
            fontName="Helvetica"
        )
        section_header_style = ParagraphStyle(
            "SectionHeader",
            fontSize=13,
            textColor=STEEL_BLUE,
            fontName="Helvetica-Bold",
            spaceBefore=14,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            "Body",
            fontSize=10,
            textColor=DARK_GRAY,
            fontName="Helvetica",
            spaceAfter=4,
            leading=15
        )
        bullet_style = ParagraphStyle(
            "Bullet",
            fontSize=10,
            textColor=DARK_GRAY,
            fontName="Helvetica",
            leftIndent=15,
            spaceAfter=4,
            leading=14
        )

        # ── Content builder ────────────────────────────────────
        story = []

        # ---- Header Banner ----
        header_data = [[
            Paragraph("ATS Resume Evaluation Report", title_style),
        ]]
        header_table = Table(header_data, colWidths=[17 * cm])
        header_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), STEEL_BLUE),
            ("TOPPADDING", (0, 0), (-1, -1), 18),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 20),
            ("RIGHTPADDING", (0, 0), (-1, -1), 20),
            ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ]))
        story.append(header_table)

        # Subheader
        sub_data = [[
            Paragraph(
                f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
                subtitle_style
            )
        ]]
        sub_table = Table(sub_data, colWidths=[17 * cm])
        sub_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#34495E")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(sub_table)
        story.append(Spacer(1, 0.5 * cm))

        # ---- Resume Name ----
        name = result_data.get("name", "Resume")
        story.append(Paragraph(f"Resume: {name}", section_header_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_BLUE))
        story.append(Spacer(1, 0.3 * cm))

        # ---- Score Summary Table ----
        story.append(Paragraph("Score Summary", section_header_style))

        final_score = result_data.get("final_score", 0)
        tfidf_score = result_data.get("tfidf_score", 0)
        sbert_score = result_data.get("sbert_score", 0)
        coverage = result_data.get("skill_coverage", 0)

        # Score color based on value
        def score_color(score):
            if score >= 70:
                return GREEN
            elif score >= 45:
                return ORANGE
            else:
                return RED

        score_data = [
            ["Metric", "Score", "Weight", "Interpretation"],
            ["TF-IDF Keyword Match", f"{tfidf_score:.1f}%", "40%",
             "High" if tfidf_score >= 60 else "Medium" if tfidf_score >= 35 else "Low"],
            ["SBERT Semantic Match", f"{sbert_score:.1f}%", "60%",
             "High" if sbert_score >= 60 else "Medium" if sbert_score >= 35 else "Low"],
            ["Final ATS Score", f"{final_score:.1f}%", "100%",
             "Excellent" if final_score >= 75 else "Good" if final_score >= 55 else "Fair" if final_score >= 35 else "Low"],
            ["Skill Coverage", f"{coverage:.1f}%", "—",
             "Good" if coverage >= 60 else "Partial" if coverage >= 35 else "Low"],
        ]

        score_table = Table(score_data, colWidths=[5.5 * cm, 3 * cm, 2.5 * cm, 6 * cm])
        score_table.setStyle(TableStyle([
            # Header row
            ("BACKGROUND", (0, 0), (-1, 0), STEEL_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            # Alternating rows
            ("BACKGROUND", (0, 1), (-1, 1), LIGHT_GRAY),
            ("BACKGROUND", (0, 3), (-1, 3), LIGHT_GRAY),
            # Final score row highlight
            ("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#D5E8D4")),
            ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
            # Grid
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BDC3C7")),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
        ]))
        story.append(score_table)
        story.append(Spacer(1, 0.4 * cm))

        # ---- Matched Skills ----
        matched = result_data.get("matched_skills", [])
        story.append(Paragraph("Matched Skills", section_header_style))
        if matched:
            skill_text = " • ".join([s.title() for s in matched])
            story.append(Paragraph(skill_text, body_style))
        else:
            story.append(Paragraph("No matching skills detected.", body_style))
        story.append(Spacer(1, 0.3 * cm))

        # ---- Missing Skills ----
        missing = result_data.get("missing_skills", [])
        story.append(Paragraph("Missing Skills (Present in Job Description)", section_header_style))
        if missing:
            for skill in missing[:20]:  # Show max 20
                story.append(Paragraph(f"✗  {skill.title()}", bullet_style))
        else:
            story.append(Paragraph("All required skills are present in your resume!", body_style))
        story.append(Spacer(1, 0.3 * cm))

        # ---- Recommendations ----
        recs = result_data.get("recommendations", [])
        story.append(Paragraph("Recommendations", section_header_style))
        if recs:
            for i, rec in enumerate(recs, 1):
                story.append(Paragraph(f"{i}. {rec}", bullet_style))
        else:
            story.append(Paragraph("No specific recommendations at this time.", body_style))
        story.append(Spacer(1, 0.5 * cm))

        # ---- Footer ----
        story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_BLUE))
        footer_style = ParagraphStyle(
            "Footer",
            fontSize=8,
            textColor=colors.gray,
            alignment=TA_CENTER,
            fontName="Helvetica"
        )
        story.append(Paragraph(
            "Generated by AI-Powered ATS Resume Evaluation System | Confidential",
            footer_style
        ))

        # ── Build PDF ──────────────────────────────────────────
        doc.build(story)
        return report_path

    except Exception as e:
        raise RuntimeError(f"PDF generation failed: {e}")
