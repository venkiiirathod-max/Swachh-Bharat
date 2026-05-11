from flask import Blueprint, render_template, redirect, url_for, flash, send_file, request
from flask_login import login_required, current_user
from app import db
from app.models.complaint import Complaint
from app.models.report import Report
from app.utils.decorators import admin_required
from config import Config
from datetime import datetime, timedelta
import io
import os

reports_bp = Blueprint('reports', __name__)

def generate_pdf_report(title, complaints, period_str):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import inch

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=0.75*inch, leftMargin=0.75*inch,
                                topMargin=1*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        elements = []

        # Header
        title_style = ParagraphStyle('Title', parent=styles['Title'],
                                     fontSize=18, textColor=colors.HexColor('#2d6a4f'),
                                     spaceAfter=6)
        elements.append(Paragraph('🌿 Swachh Bharat Waste Tracker', title_style))
        elements.append(Paragraph(title, styles['Heading2']))
        elements.append(Paragraph(f'Generated: {datetime.now().strftime("%d %b %Y %I:%M %p")} | Period: {period_str}',
                                   styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Stats summary
        total = len(complaints)
        resolved = sum(1 for c in complaints if c.status == 'Resolved')
        pending = sum(1 for c in complaints if c.status == 'Pending')
        in_progress = sum(1 for c in complaints if c.status == 'In Progress')
        rate = round(resolved/total*100, 1) if total > 0 else 0

        summary_data = [
            ['Total Complaints', 'Resolved', 'Pending', 'In Progress', 'Resolution Rate'],
            [str(total), str(resolved), str(pending), str(in_progress), f'{rate}%']
        ]
        summary_table = Table(summary_data, colWidths=[1.2*inch]*5)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2d6a4f')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#f0f7f4'), colors.white]),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cde0d5')),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))

        # Complaints table
        elements.append(Paragraph('Complaint Details', styles['Heading3']))
        elements.append(Spacer(1, 0.1*inch))
        table_data = [['#', 'Complaint No', 'Category', 'Ward', 'Status', 'Date']]
        for i, c in enumerate(complaints[:50], 1):
            table_data.append([
                str(i), c.complaint_no, c.category[:20],
                c.ward[:25], c.status,
                c.created_at.strftime('%d %b %Y')
            ])

        col_widths = [0.4*inch, 1.5*inch, 1.4*inch, 1.6*inch, 1.0*inch, 0.9*inch]
        t = Table(table_data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#52b788')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f0f7f4')]),
            ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#cde0d5')),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ]))
        elements.append(t)

        doc.build(elements)
        buffer.seek(0)
        return buffer
    except Exception as e:
        return None

@reports_bp.route('/')
@login_required
@admin_required
def index():
    reports = Report.query.order_by(Report.created_at.desc()).limit(20).all()
    return render_template('reports/index.html', reports=reports)

@reports_bp.route('/generate', methods=['POST'])
@login_required
@admin_required
def generate():
    report_type = request.form.get('report_type', 'daily')
    ward = request.form.get('ward', '')

    today = datetime.utcnow()
    if report_type == 'daily':
        start = today.replace(hour=0, minute=0, second=0, microsecond=0)
        end = today
        period_str = today.strftime('%d %b %Y')
        title = f'Daily Report - {period_str}'
    elif report_type == 'weekly':
        start = today - timedelta(days=7)
        end = today
        period_str = f'{start.strftime("%d %b")} - {end.strftime("%d %b %Y")}'
        title = f'Weekly Report - {period_str}'
    else:
        start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = today
        period_str = today.strftime('%B %Y')
        title = f'Monthly Report - {period_str}'

    query = Complaint.query.filter(
        Complaint.created_at >= start,
        Complaint.created_at <= end,
        Complaint.is_fake == False
    )
    if ward:
        query = query.filter_by(ward=ward)
        title += f' | {ward}'

    complaints = query.all()
    pdf_buffer = generate_pdf_report(title, complaints, period_str)

    if pdf_buffer:
        report = Report(
            title=title,
            report_type=report_type,
            ward=ward or 'All Wards',
            generated_by=current_user.id,
            total_complaints=len(complaints),
            resolved_count=sum(1 for c in complaints if c.status == 'Resolved'),
            pending_count=sum(1 for c in complaints if c.status == 'Pending'),
            in_progress_count=sum(1 for c in complaints if c.status == 'In Progress'),
            period_start=start,
            period_end=end
        )
        db.session.add(report)
        db.session.commit()
        flash(f'Report generated: {title}', 'success')

        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'SBWT_{report_type}_{today.strftime("%Y%m%d")}.pdf'
        )
    else:
        flash('Failed to generate PDF. Check if reportlab is installed.', 'danger')
        return redirect(url_for('reports.index'))
