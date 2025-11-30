from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.graphics.shapes import Drawing, Circle, Line
from reportlab.graphics import renderPDF
from datetime import datetime
import os

def create_brain_logo():
    """Create BrainScan colorful brain logo with Teal + Navy Blue theme"""
    d = Drawing(80, 80)
    
    # Teal and Navy Blue themed brain icon
    # Left hemisphere (Teal shades)
    left_top = Circle(20, 45, 15, fillColor=colors.HexColor('#008080'), 
                      strokeColor=colors.HexColor('#003366'), strokeWidth=3)
    d.add(left_top)
    
    left_bottom = Circle(20, 22, 13, fillColor=colors.HexColor('#20B2AA'), 
                        strokeColor=colors.HexColor('#003366'), strokeWidth=3)
    d.add(left_bottom)
    
    # Right hemisphere (Navy Blue shades)
    right_top = Circle(60, 45, 15, fillColor=colors.HexColor('#000080'), 
                       strokeColor=colors.HexColor('#003366'), strokeWidth=3)
    d.add(right_top)
    
    right_bottom = Circle(60, 22, 13, fillColor=colors.HexColor('#1E3A8A'), 
                         strokeColor=colors.HexColor('#003366'), strokeWidth=3)
    d.add(right_bottom)
    
    # Center dividing line
    center_line = Line(40, 12, 40, 58, strokeColor=colors.HexColor('#002244'), strokeWidth=3)
    d.add(center_line)
    
    return d

def generate_result_pdf(exam_data, patient_data, output_path, config):
    """
    Generate colorful PDF report with Teal + Navy Blue theme matching MRI Analysis Result
    """
    doc = SimpleDocTemplate(
        output_path, 
        pagesize=letter,
        leftMargin=0.75*inch,
        rightMargin=0.75*inch,
        topMargin=0.6*inch,
        bottomMargin=0.6*inch
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Teal + Navy Blue color palette
    navy_blue = colors.HexColor('#000080')          # Navy Blue
    dark_navy = colors.HexColor('#003366')          # Dark Navy
    teal = colors.HexColor('#008080')               # Teal
    light_teal = colors.HexColor('#20B2AA')         # Light Sea Green
    
    # Gradient-like backgrounds
    teal_bg_dark = colors.HexColor('#D4F1F4')
    teal_bg_light = colors.HexColor('#E8F8F9')
    navy_bg_light = colors.HexColor('#E6E9F0')
    
    # ==================== CUSTOM STYLES ====================
    
    # Main Title - Bold Navy/Teal
    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Heading1'],
        fontSize=32,
        textColor=navy_blue,
        spaceAfter=10,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        leading=38
    )
    
    # Subtitle
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=18,
        textColor=teal,
        spaceAfter=25,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        leading=22
    )
    
    # Section Heading
    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=dark_navy,
        spaceAfter=12,
        spaceBefore=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        leading=20
    )
    
    # Info text
    info_style = ParagraphStyle(
        'InfoStyle',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#2C3E50'),
        leading=14
    )
    
    # ==================== HEADER ====================
    
    # Centered Logo
    logo = create_brain_logo()
    story.append(logo)
    story.append(Spacer(1, 0.15*inch))
    
    # Title
    story.append(Paragraph("BrainScan", title_style))
    story.append(Paragraph("AI-Powered Brain Tumor Detection Report", subtitle_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Report metadata with teal/navy accents
    report_date = datetime.now().strftime('%B %d, %Y at %I:%M %p')
    exam_id = exam_data.get('exam_id', 'N/A')
    
    metadata_data = [
        ['Report Generated', report_date],
        ['Examination ID', exam_id],
    ]
    
    metadata_table = Table(metadata_data, colWidths=[2.5*inch, 3.5*inch])
    metadata_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), teal_bg_light),
        ('TEXTCOLOR', (0, 0), (-1, -1), navy_blue),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, light_teal),
    ]))
    
    story.append(metadata_table)
    story.append(Spacer(1, 0.3*inch))
    
    # ==================== PATIENT INFORMATION ====================
    
    story.append(Paragraph("PATIENT INFORMATION", section_heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    patient_data_list = [
        ['Patient ID', patient_data.get('patient_id', 'N/A')],
        ['Full Name', patient_data.get('name', 'N/A')],
        ['Age', str(patient_data.get('age', 'N/A'))],
        ['Gender', patient_data.get('sex', 'N/A')],
        ['Date of Birth', patient_data.get('dob', 'N/A')],
        ['Contact', patient_data.get('contact', 'N/A')],
    ]
    
    patient_table = Table(patient_data_list, colWidths=[2.2*inch, 3.8*inch])
    patient_table.setStyle(TableStyle([
        # Alternating row colors with teal/navy shades
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#B8E6E8')),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#CFF0F2')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#B8E6E8')),
        ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#CFF0F2')),
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#B8E6E8')),
        ('BACKGROUND', (0, 5), (-1, 5), colors.HexColor('#CFF0F2')),
        
        ('TEXTCOLOR', (0, 0), (-1, -1), dark_navy),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1.5, teal),
        ('LINEBELOW', (0, -1), (-1, -1), 2, navy_blue),
    ]))
    
    story.append(patient_table)
    story.append(Spacer(1, 0.35*inch))
    
    # ==================== DIAGNOSIS RESULTS ====================
    
    story.append(Paragraph("DIAGNOSIS RESULTS", section_heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    tumor_type = exam_data.get('tumor_type', 'Unknown')
    tumor_display = tumor_type.upper().replace('_', ' ').replace('NOTUMOR', 'NO TUMOR')
    confidence = exam_data.get('confidence', 0)
    tumor_size = exam_data.get('tumor_size', 0)
    
    # Color-code by tumor type
    if 'glioma' in tumor_type.lower():
        result_color = colors.HexColor('#FF6B6B')
        result_label = '🔴 GLIOMA'
    elif 'meningioma' in tumor_type.lower():
        result_color = colors.HexColor('#4ECDC4')
        result_label = '🔵 MENINGIOMA'
    elif 'pituitary' in tumor_type.lower():
        result_color = colors.HexColor('#FFD93D')
        result_label = '🟡 PITUITARY'
    else:
        result_color = colors.HexColor('#6BCF7F')
        result_label = '🟢 NO TUMOR'
    
    diagnosis_data_list = [
        ['Tumor Classification', result_label],
        ['AI Confidence', f"{confidence:.2f}%"],
        ['Estimated Size', f"{tumor_size:.2f} cm²" if tumor_size > 0 else "Not Applicable"],
        ['Analysis Status', '✓ Completed Successfully'],
    ]
    
    diagnosis_table = Table(diagnosis_data_list, colWidths=[2.2*inch, 3.8*inch])
    diagnosis_table.setStyle(TableStyle([
        # Gradient teal/navy backgrounds
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7DD3D6')),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#9FE0E3')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#C1ECF0')),
        ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#DFF6F8')),
        
        ('TEXTCOLOR', (0, 0), (0, -1), navy_blue),
        ('TEXTCOLOR', (1, 0), (1, 0), result_color),  # Colored tumor type
        ('TEXTCOLOR', (1, 1), (1, -1), colors.HexColor('#2C3E50')),
        
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1.5, light_teal),
        ('LINEBELOW', (0, -1), (-1, -1), 2, navy_blue),
    ]))
    
    story.append(diagnosis_table)
    story.append(Spacer(1, 0.3*inch))
    
    # ==================== MRI ANALYSIS IMAGE ====================
    
    if exam_data.get('heatmap_path') and os.path.exists(exam_data['heatmap_path']):
        story.append(Paragraph("MRI SCAN ANALYSIS", section_heading_style))
        story.append(Spacer(1, 0.15*inch))
        
        try:
            # Centered image with border
            img = RLImage(exam_data['heatmap_path'], width=4.5*inch, height=4.5*inch)
            img_table = Table([[img]], colWidths=[6*inch])
            img_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOX', (0, 0), (-1, -1), 2, teal),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FAFAFA')),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(img_table)
            
            caption_style = ParagraphStyle(
                'Caption',
                parent=styles['Normal'],
                fontSize=10,
                textColor=teal,
                alignment=TA_CENTER,
                fontName='Helvetica-Oblique'
            )
            story.append(Spacer(1, 0.08*inch))
            story.append(Paragraph("Grad-CAM Heatmap Visualization", caption_style))
        except Exception as e:
            story.append(Paragraph("Image could not be loaded", info_style))
        
        story.append(Spacer(1, 0.25*inch))
    
    # ==================== RECOMMENDATIONS ====================
    
    if exam_data.get('doctor_notes'):
        story.append(Paragraph("CLINICAL RECOMMENDATIONS", section_heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        notes_style = ParagraphStyle(
            'NotesStyle',
            parent=styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2C3E50'),
            leading=16,
            leftIndent=30,
            rightIndent=30
        )
        
        notes_box = Table([[exam_data['doctor_notes']]], colWidths=[6*inch])
        notes_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), teal_bg_light),
            ('BOX', (0, 0), (-1, -1), 2, light_teal),
            ('TOPPADDING', (0, 0), (-1, -1), 15),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
            ('LEFTPADDING', (0, 0), (-1, -1), 20),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(notes_box)
        story.append(Spacer(1, 0.2*inch))
    
    # ==================== FOOTER ====================
    
    story.append(Spacer(1, 0.4*inch))
    
    footer_heading_style = ParagraphStyle(
        'FooterHeading',
        parent=styles['Normal'],
        fontSize=14,
        fontName='Helvetica-Bold',
        textColor=navy_blue,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    
    footer_style = ParagraphStyle(
        'FooterStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#555555'),
        alignment=TA_CENTER,
        leading=13
    )
    
    story.append(Paragraph("BrainScan - AI Diagnostics Center", footer_heading_style))
    story.append(Paragraph(f"{config.get('CLINIC_ADDRESS', 'Medical Plaza, Health District')}", footer_style))
    story.append(Paragraph(f"Phone: {config.get('CLINIC_PHONE', '(555) 123-4567')} | Email: {config.get('CLINIC_EMAIL', 'contact@brainscan.ai')}", footer_style))
    story.append(Paragraph(f"{config.get('CLINIC_HOURS', 'Open Monday - Friday, 8:00 AM - 6:00 PM')}", footer_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Disclaimer
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#888888'),
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique',
        leading=10
    )
    
    disclaimer_text = """
    <b>Medical Disclaimer:</b> This AI-generated report should be reviewed by a qualified medical professional. 
    Results are for diagnostic assistance only and should not be used as the sole basis for treatment decisions.
    """
    
    story.append(Paragraph(disclaimer_text, disclaimer_style))
    
    # Build PDF
    doc.build(story)
    return output_path
