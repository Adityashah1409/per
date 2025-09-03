from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from datetime import datetime

# ---- Customize certificate function ----
def create_certificate(student_name, date_str, teacher_name, principal_name):
    doc = SimpleDocTemplate("certificate.pdf", pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom centered styles
    title_style = ParagraphStyle(
        'title_style',
        parent=styles['Title'],
        fontSize=24,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    name_style = ParagraphStyle(
        'name_style',
        parent=styles['Normal'],
        fontSize=20,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    normal_center = ParagraphStyle(
        'normal_center',
        parent=styles['Normal'],
        fontSize=14,
        alignment=TA_CENTER
    )

    # ---- Content (story) ----
    story = []
    story.append(Spacer(1, 100))  # Top padding

    # Title
    story.append(Paragraph("Certificate of Excellence", title_style))
    story.append(Spacer(1, 40))

    # Recipient
    story.append(Paragraph(f"This certificate is proudly presented to", normal_center))
    story.append(Spacer(1, 20))
    story.append(Paragraph(f"<b>{student_name}</b>", name_style))
    story.append(Spacer(1, 20))

    # Body text
    story.append(Paragraph("For outstanding performance and dedication.", normal_center))
    story.append(Spacer(1, 40))

    # Date + Signatures section
    story.append(Paragraph(f"Date: {date_str}", normal_center))
    story.append(Spacer(1, 60))

    story.append(Paragraph(f"__________________________               __________________________", normal_center))
    story.append(Paragraph(f"{teacher_name}                                    {principal_name}", normal_center))

    # ---- Border callback ----
    def add_border(canvas, doc):
        width, height = letter
        # Replace with your own border file path
        canvas.drawImage(
            r"D:\Work Place\PER\border2.png",
            0, 0,
            width=width,
            height=height,
            preserveAspectRatio=False,
            mask='auto'
        )

    # Build PDF with border on each page
    doc.build(story, onFirstPage=add_border, onLaterPages=add_border)


# ---- Example usage ----
create_certificate(
    student_name="John Doe",
    date_str=datetime.today().strftime("%d %B %Y"),
    teacher_name="Mr. Smith",
    principal_name="Dr. Brown"
)
