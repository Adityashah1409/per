from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import HexColor, black, gold, white
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
from models import CertificateTemplate

def hex_to_color(hex_string):
    try:
        return HexColor(hex_string)
    except:
        return black

def draw_ornamental_border(c, width, height, config):
    """Draw beautiful ornamental border"""
    margin = 40
    border_color = hex_to_color(config.get('colors', {}).get('primary', '#D4AF37'))
    accent_color = hex_to_color(config.get('colors', {}).get('accent', '#8B4513'))
    
    c.setStrokeColor(border_color)
    c.setLineWidth(4)
    
    # Outer border
    c.rect(margin, margin, width - 2*margin, height - 2*margin)
    
    # Inner decorative border
    inner_margin = margin + 20
    c.setStrokeColor(accent_color)
    c.setLineWidth(2)
    c.rect(inner_margin, inner_margin, width - 2*inner_margin, height - 2*inner_margin)
    
    # Corner decorations
    corner_size = 40
    corners = [
        (margin + 15, height - margin - 15),  # Top left
        (width - margin - 15, height - margin - 15),  # Top right
        (margin + 15, margin + 15),  # Bottom left
        (width - margin - 15, margin + 15)  # Bottom right
    ]
    
    c.setStrokeColor(border_color)
    c.setLineWidth(3)
    
    for x, y in corners:
        # Decorative corner elements
        c.arc(x - corner_size/2, y - corner_size/2, x + corner_size/2, y + corner_size/2, 0, 90)
        c.line(x - corner_size/3, y, x + corner_size/3, y)
        c.line(x, y - corner_size/3, x, y + corner_size/3)

def draw_decorative_elements(c, width, height, colors):
    """Add decorative flourishes and elements"""
    primary = hex_to_color(colors.get('primary', '#D4AF37'))
    accent = hex_to_color(colors.get('accent', '#8B4513'))
    
    # Top decorative line
    c.setStrokeColor(primary)
    c.setLineWidth(3)
    line_y = height - 160
    c.line(width/2 - 150, line_y, width/2 + 150, line_y)
    
    # Decorative circles at line ends
    c.setFillColor(accent)
    c.circle(width/2 - 150, line_y, 6, fill=1)
    c.circle(width/2 + 150, line_y, 6, fill=1)
    
    # Central decorative element
    c.setFillColor(primary)
    c.circle(width/2, line_y, 10, fill=1)
    
    # Bottom decorative elements
    bottom_y = 200
    c.setStrokeColor(accent)
    c.setLineWidth(2)
    
    # Left flourish
    c.arc(150, bottom_y - 30, 250, bottom_y + 30, 0, 180)
    # Right flourish
    c.arc(width - 250, bottom_y - 30, width - 150, bottom_y + 30, 0, 180)

def generate_enhanced_certificate(event, student, certificate_folder):
    """Enhanced certificate with left/right signatures and extra event details"""
    filename = f"certificate_{student.id}_{event.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(certificate_folder, filename)
    
    try:
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        # Clean background (no borders as requested)
        c.setFillColor(white)
        c.rect(0, 0, width, height, fill=1)
        
        # Subtle watermark
        c.saveState()
        c.setFillColor(HexColor('#F5F5F5'))
        c.setFont("Helvetica-Bold", 80)
        c.rotate(45)
        c.setFillAlpha(0.03)
        c.drawString(150, -50, "CERTIFIED")
        c.restoreState()
        
        # Organization name at top
        c.setFont("Helvetica-Bold", 18)
        c.setFillColor(HexColor('#2C3E50'))
        c.drawCentredString(width/2, height - 80, event.organizer.upper())
        
        # Main title
        c.setFont("Helvetica-Bold", 36)
        c.setFillColor(HexColor('#D4AF37'))
        title_y = height - 130
        c.drawCentredString(width/2, title_y, "CERTIFICATE")
        
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(width/2, title_y - 35, "OF ACHIEVEMENT")
        
        # Presentation text
        c.setFont("Helvetica-Oblique", 16)
        c.setFillColor(HexColor('#555555'))
        text_y = height - 200
        c.drawCentredString(width/2, text_y, "This is proudly presented to")
        
        # Student name with background highlight
        name_y = text_y - 60
        name_width = c.stringWidth(student.name.upper(), "Helvetica-Bold", 32)
        
        # Name highlight background
        c.setFillColor(HexColor('#F8F9FA'))
        c.setStrokeColor(HexColor('#D4AF37'))
        c.setLineWidth(2)
        c.rect((width - name_width - 40)/2, name_y - 10, name_width + 40, 45, fill=1, stroke=1)
        
        # Student name
        c.setFont("Helvetica-Bold", 32)
        c.setFillColor(HexColor('#2C3E50'))
        c.drawCentredString(width/2, name_y, student.name.upper())
        
        # Achievement text
        achievement_y = name_y - 70
        c.setFont("Helvetica", 14)
        c.setFillColor(HexColor('#555555'))
        event_type_text = f" ({event.event_type.value})" if event.event_type else ""
        c.drawCentredString(width/2, achievement_y, f"for outstanding participation in {event.title}{event_type_text}")
        
        # Event title in quotes
        event_y = achievement_y - 35
        c.setFont("Helvetica-Bold", 20)
        c.setFillColor(HexColor('#D4AF37'))
        c.drawCentredString(width/2, event_y, f'"{event.title}"')
        
        # Event details section
        details_y = event_y - 50
        c.setFont("Helvetica", 13)
        c.setFillColor(HexColor('#333333'))
        
        # Basic event info
        basic_details = [
            f"Event Type: {event.event_type.value if event.event_type else 'Workshop'}",
            f"Venue: {event.location}",
            f"Date: {event.date.strftime('%B %d, %Y')}"
        ]
        
        for detail in basic_details:
            c.drawCentredString(width/2, details_y, detail)
            details_y -= 18
        
        # ✅ NEW: Additional event details after event type
        c.setFont("Helvetica", 12)
        c.setFillColor(HexColor('#666666'))
        
        # Add extra event details (customize based on your Event model)
        additional_details = []
        
        # Add duration if available
        if hasattr(event, 'duration') and event.duration:
            additional_details.append(f"Duration: {event.duration}")
        
        # Add instructor/speaker if available  
        if hasattr(event, 'instructor') and event.instructor:
            additional_details.append(f"Instructor: {event.instructor}")
        elif hasattr(event, 'speaker') and event.speaker:
            additional_details.append(f"Speaker: {event.speaker}")
        
        # Add department if available
        if hasattr(event, 'department') and event.department:
            additional_details.append(f"Department: {event.department}")
        
        # Add certificate number
        cert_number = f"Certificate No: CERT-{event.id}-{student.id}-{datetime.now().strftime('%Y%m')}"
        additional_details.append(cert_number)
        
        # Draw additional details
        for detail in additional_details:
            c.drawCentredString(width/2, details_y, detail)
            details_y -= 15
        
        # ✅ NEW: Dual signature section (Left + Right)
        signature_y = 120
        
        # LEFT SIGNATURE
        left_sig_x = 150
        
        # Left signature image
        left_sig_path = os.path.join('static', 'uploads', 'signatures', 'director_signature.png')
        if os.path.exists(left_sig_path):
            c.drawImage(left_sig_path, left_sig_x - 50, signature_y + 10, 
                       width=100, height=40, preserveAspectRatio=True)
        
        # Left signature line and label
        c.setStrokeColor(HexColor('#333333'))
        c.setLineWidth(1)
        c.line(left_sig_x - 60, signature_y, left_sig_x + 60, signature_y)
        
        c.setFont("Helvetica", 11)
        c.setFillColor(HexColor('#333333'))
        c.drawCentredString(left_sig_x, signature_y - 15, "Director/Principal")
        
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColor(HexColor('#666666'))
        c.drawCentredString(left_sig_x, signature_y - 30, "Authorized Signature")
        
        # RIGHT SIGNATURE  
        right_sig_x = width - 150
        
        # Right signature image
        right_sig_path = os.path.join('static', 'uploads', 'signatures', 'coordinator_signature.png')
        if os.path.exists(right_sig_path):
            c.drawImage(right_sig_path, right_sig_x - 50, signature_y + 10, 
                       width=100, height=40, preserveAspectRatio=True)
        
        # Right signature line and label
        c.line(right_sig_x - 60, signature_y, right_sig_x + 60, signature_y)
        
        c.setFont("Helvetica", 11)
        c.setFillColor(HexColor('#333333'))
        c.drawCentredString(right_sig_x, signature_y - 15, "Program Coordinator")
        
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColor(HexColor('#666666'))
        c.drawCentredString(right_sig_x, signature_y - 30, f"Date: {datetime.now().strftime('%B %d, %Y')}")
        
        # Certificate ID at bottom
        c.setFont("Helvetica", 8)
        c.setFillColor(HexColor('#999999'))
        cert_id = f"Certificate ID: CERT-{event.id}-{student.id}-{datetime.now().strftime('%Y%m%d')}"
        c.drawCentredString(width/2, 40, cert_id)
        
        # Footer text
        c.setFont("Helvetica-Oblique", 7)
        c.drawCentredString(width/2, 25, "Generated by Certificate Management System")
        
        c.save()
        return filepath
        
    except Exception as e:
        print(f"Error generating enhanced certificate: {e}")
        return None

def generate_premium_certificate(event, student, template, certificate_folder):
    """Generate a premium, professional certificate"""
    filename = f"certificate_{student.id}_{event.id}_{template.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(certificate_folder, filename)
    
    try:
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        config = template.template_config
        colors = config.get('colors', {})
        fonts = config.get('fonts', {})
        
        # Background gradient effect
        c.setFillColor(HexColor('#FAFAFA'))
        c.rect(0, 0, width, height, fill=1)
        
        # Add subtle watermark
        c.saveState()
        c.setFillColor(HexColor('#F5F5F5'))
        c.setFont("Helvetica-Bold", 120)
        c.rotate(45)
        c.setFillAlpha(0.05)
        c.drawString(200, -100, "CERTIFIED")
        c.restoreState()
        
        # Draw ornamental border
        draw_ornamental_border(c, width, height, config)
        
        # Header section with logo space
        if template.logo_image and os.path.exists(template.logo_image):
            c.drawImage(template.logo_image, 80, height - 130, 80, 80, preserveAspectRatio=True)
        
        # Institution name
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(hex_to_color(colors.get('text', '#333333')))
        c.drawCentredString(width/2, height - 80, event.organizer.upper())
        
        # Main title with elegant styling
        c.setFont("Helvetica-Bold", 42)
        c.setFillColor(hex_to_color(colors.get('primary', '#D4AF37')))
        title_y = height - 140
        c.drawCentredString(width/2, title_y, "CERTIFICATE")
        
        c.setFont("Helvetica-Bold", 28)
        c.drawCentredString(width/2, title_y - 35, "OF ACHIEVEMENT")
        
        # Add decorative elements
        draw_decorative_elements(c, width, height, colors)
        
        # Certification text
        c.setFont("Helvetica-Oblique", 18)
        c.setFillColor(hex_to_color(colors.get('text', '#555555')))
        text_y = height - 220
        c.drawCentredString(width/2, text_y, "This is proudly presented to")
        
        # Student name with elegant box
        name_y = text_y - 60
        name_box_width = len(student.name) * 18 + 60
        name_box_height = 50
        
        # Name background box
        c.setFillColor(hex_to_color(colors.get('primary', '#D4AF37')))
        c.setStrokeColor(hex_to_color(colors.get('accent', '#8B4513')))
        c.setLineWidth(2)
        c.rect((width - name_box_width)/2, name_y - 15, name_box_width, name_box_height, fill=1, stroke=1)
        
        # Student name
        c.setFont("Helvetica-Bold", 36)
        c.setFillColor(white)
        c.drawCentredString(width/2, name_y + 5, student.name.upper())
        
        # Achievement description
        achievement_y = name_y - 80
        c.setFont("Helvetica", 16)
        c.setFillColor(hex_to_color(colors.get('text', '#444444')))
        # Include event type in description
        event_type_text = f" ({event.event_type.value})" if event.event_type else ""
        c.drawCentredString(width/2, achievement_y, f"for outstanding participation in {event.title}{event_type_text}")
        
        # Event title with highlight
        event_y = achievement_y - 50
        c.setFont("Helvetica-Bold", 24)
        c.setFillColor(hex_to_color(colors.get('primary', '#D4AF37')))
        c.drawCentredString(width/2, event_y, f'"{event.title}"')
        
        # Event details box
        details_y = event_y - 100
        details_box_height = 80
        details_box_width = 400
        
        # Details background
        c.setFillColor(HexColor('#F8F9FA'))
        c.setStrokeColor(hex_to_color(colors.get('accent', '#8B4513')))
        c.setLineWidth(1)
        c.rect((width - details_box_width)/2, details_y - details_box_height/2, 
               details_box_width, details_box_height, fill=1, stroke=1)
        
        # Event details text
        c.setFont("Helvetica", 13)
        c.setFillColor(hex_to_color(colors.get('text', '#333333')))
        
        details_lines = [
            f"Event Type: {event.event_type.value if event.event_type else 'Workshop'}",
            f"Venue: {event.location}",
            f"Date: {event.date.strftime('%B %d, %Y')}"
        ]
        
        for i, line in enumerate(details_lines):
            c.drawCentredString(width/2, details_y + 20 - (i * 18), line)
        
        # Signature section
        signature_y = 140
        
        # Left signature area
        left_sig_x = 120
        if template.signature_image and os.path.exists(template.signature_image):
            c.drawImage(template.signature_image, left_sig_x - 40, signature_y, 80, 30, preserveAspectRatio=True)
        
        c.setFont("Helvetica", 11)
        c.setFillColor(black)
        c.drawCentredString(left_sig_x, signature_y - 15, "Director/Principal")
        c.setLineWidth(1)
        c.line(left_sig_x - 60, signature_y - 20, left_sig_x + 60, signature_y - 20)
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(left_sig_x, signature_y - 35, "Authorized Signature")
        
        # Right date area
        right_date_x = width - 120
        c.setFont("Helvetica", 11)
        c.drawCentredString(right_date_x, signature_y - 15, f"{datetime.now().strftime('%B %d, %Y')}")
        c.line(right_date_x - 60, signature_y - 20, right_date_x + 60, signature_y - 20)
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(right_date_x, signature_y - 35, "Date of Issue")
        
        # Certificate ID
        c.setFont("Helvetica", 8)
        c.setFillColor(HexColor('#888888'))
        cert_id = f"CERT-{event.id}-{student.id}-{datetime.now().strftime('%Y%m%d')}"
        c.drawString(60, 60, f"Certificate ID: {cert_id}")
        
        # Footer
        c.setFont("Helvetica-Oblique", 8)
        c.setFillColor(hex_to_color(colors.get('accent', '#8B4513')))
        c.drawCentredString(width/2, 40, f"Generated using {template.name} • Certificate Management System")
        
        c.save()
        return filepath
        
    except Exception as e:
        print(f"Error generating premium certificate: {e}")
        return None

def generate_certificate_with_template(event, student, template, certificate_folder):
    """Generate certificate using specific template"""
    return generate_premium_certificate(event, student, template, certificate_folder)

def generate_basic_certificate(event, student, certificate_folder):
    """Enhanced basic certificate generation"""
    filename = f"certificate_{student.id}_{event.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(certificate_folder, filename)
    
    c = canvas.Canvas(filepath, pagesize=A4)
    width, height = A4
    
    # Background
    c.setFillColor(HexColor('#FAFAFA'))
    c.rect(0, 0, width, height, fill=1)
    
    # Border
    c.setStrokeColor(gold)
    c.setLineWidth(4)
    c.rect(40, 40, width-80, height-80)
    
    # Title
    c.setFont("Helvetica-Bold", 36)
    c.setFillColor(gold)
    c.drawCentredString(width/2, height-120, "CERTIFICATE OF ACHIEVEMENT")
    
    # Decorative line
    c.setStrokeColor(HexColor('#8B4513'))
    c.setLineWidth(2)
    c.line(150, height-140, width-150, height-140)
    
    # Content
    c.setFont("Helvetica", 18)
    c.setFillColor(black)
    c.drawCentredString(width/2, height-180, "This is to certify that")
    
    c.setFont("Helvetica-Bold", 30)
    c.setFillColor(gold)
    c.drawCentredString(width/2, height-220, student.name.upper())
    
    c.setFont("Helvetica", 16)
    c.setFillColor(black)
    event_type_text = f" ({event.event_type.value})" if event.event_type else ""
    c.drawCentredString(width/2, height-270, f"has successfully participated in{event_type_text}")
    
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(gold)
    c.drawCentredString(width/2, height-310, event.title)
    
    # Event details
    c.setFont("Helvetica", 14)
    c.drawCentredString(width/2, height-360, f"Organized by: {event.organizer}")
    c.drawCentredString(width/2, height-380, f"Location: {event.location}")
    c.drawCentredString(width/2, height-400, f"Date: {event.date.strftime('%B %d, %Y')}")
    
    c.save()
    return filepath

def generate_certificate_pdf(event, student, certificate_folder, template_id=None):
    """Main function to generate certificate with event type logic"""
    template = None
    
    if template_id:
        template = CertificateTemplate.query.get(template_id)
    
    # Auto-detect certificate style based on event type and title
    event_type = event.event_type.value.lower() if event.event_type else ""
    event_title = event.title.lower()
    
    # Use research certificate for academic events
    if (event_type in ['lecture', 'seminar'] or 
        'research' in event_title or 
        'lecture' in event_title or
        'seminar' in event_title):
        return generate_research_certificate(event, student, certificate_folder)
    
    # Use template if available
    if template:
        return generate_certificate_with_template(event, student, template, certificate_folder)
    
    # Fallback to basic certificate
    return generate_basic_certificate(event, student, certificate_folder)

def generate_bulk_certificates(event, students, certificate_folder, template_id=None):
    """Generate bulk certificates with event type support"""
    pdf_paths = []
    
    for student in students:
        try:
            pdf_path = generate_certificate_pdf(event, student, certificate_folder, template_id)
            pdf_paths.append(pdf_path)
            print(f"Generated certificate for {student.name}: {pdf_path}")
        except Exception as e:
            print(f"Failed to generate certificate for {student.name}: {e}")
            pdf_paths.append(None)
    
    return pdf_paths
