import io
import os
from datetime import datetime
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

class ReportGenerator:
    @staticmethod
    def generate_attendance_pdf(
        title: str,
        session_info: Dict[str, Any],
        records: List[Dict[str, Any]],
        institution_name: str = "Smart Institute of Technology"
    ) -> bytes:
        """Generate high-quality PDF attendance report using ReportLab."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        elements = []
        styles = getSampleStyleSheet()

        # Styles
        inst_style = ParagraphStyle(
            "InstitutionHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#1e3a8a"),
            alignment=1 # Center
        )
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#334155"),
            alignment=1
        )
        meta_style = ParagraphStyle(
            "MetaText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#475569")
        )

        elements.append(Paragraph(institution_name.upper(), inst_style))
        elements.append(Paragraph(f"<b>{title}</b>", title_style))
        elements.append(Spacer(1, 10))
        elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563eb"), spaceAfter=10))

        # Metadata box
        date_str = session_info.get("date", datetime.utcnow().strftime("%Y-%m-%d"))
        course_str = session_info.get("course", "General Attendance")
        dept_str = session_info.get("department", "All Departments")
        faculty_str = session_info.get("faculty", "Authorized Faculty")

        meta_data = [
            [
                Paragraph(f"<b>Session / Date:</b> {date_str}", meta_style),
                Paragraph(f"<b>Course:</b> {course_str}", meta_style)
            ],
            [
                Paragraph(f"<b>Department:</b> {dept_str}", meta_style),
                Paragraph(f"<b>Faculty / Proctor:</b> {faculty_str}", meta_style)
            ]
        ]
        meta_table = Table(meta_data, colWidths=[270, 270])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
            ('PADDING', (0,0), (-1,-1), 6),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 15))

        # Attendance Records Table
        table_data = [
            ["#", "Registration ID", "Student Name", "Status", "Verification", "Timestamp"]
        ]

        present_cnt = 0
        late_cnt = 0
        absent_cnt = 0

        for idx, rec in enumerate(records, start=1):
            st = rec.get("status", "absent").lower()
            if st == "present":
                present_cnt += 1
            elif st == "late":
                late_cnt += 1
            else:
                absent_cnt += 1

            table_data.append([
                str(idx),
                rec.get("registration_id", "N/A"),
                rec.get("student_name", "Unknown"),
                st.upper(),
                f"{round(rec.get('verification_score', 0.0) * 100, 1)}%",
                rec.get("timestamp", "-")
            ])

        records_table = Table(table_data, colWidths=[30, 95, 185, 75, 75, 80])
        records_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('ALIGN', (2,1), (2,-1), 'LEFT'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        elements.append(records_table)
        elements.append(Spacer(1, 15))

        # Summary Statistics Table
        total = present_cnt + late_cnt + absent_cnt
        rate = round(((present_cnt + late_cnt) / total * 100.0), 1) if total > 0 else 0.0

        summary_data = [
            ["Total Registered", "Present", "Late", "Absent", "Attendance Rate"],
            [str(total), str(present_cnt), str(late_cnt), str(absent_cnt), f"{rate}%"]
        ]
        sum_table = Table(summary_data, colWidths=[108, 108, 108, 108, 108])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e0e7ff")),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#c7d2fe")),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        elements.append(sum_table)

        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_attendance_excel(
        title: str,
        session_info: Dict[str, Any],
        records: List[Dict[str, Any]]
    ) -> bytes:
        """Generate formatted Excel report with styling and auto-filters."""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance Report"

        # Headers
        ws.merge_cells("A1:F1")
        ws["A1"] = title
        ws["A1"].font = Font(name="Calibri", size=16, bold=True, color="1E3A8A")
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")

        ws.merge_cells("A2:F2")
        ws["A2"] = f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC"
        ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="64748B")
        ws["A2"].alignment = Alignment(horizontal="center")

        # Table Column Headers
        headers = ["#", "Registration ID", "Student Full Name", "Status", "Verification Score", "Marked At"]
        ws.append([]) # row 3 blank
        ws.append(headers) # row 4

        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        thin_border = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )

        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=4, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Fills for status
        fill_present = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
        fill_late = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
        fill_absent = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

        row_idx = 5
        for idx, rec in enumerate(records, start=1):
            st = str(rec.get("status", "absent")).lower()
            ws.cell(row=row_idx, column=1, value=idx)
            ws.cell(row=row_idx, column=2, value=rec.get("registration_id", "N/A"))
            ws.cell(row=row_idx, column=3, value=rec.get("student_name", "Unknown"))
            
            st_cell = ws.cell(row=row_idx, column=4, value=st.upper())
            if st == "present":
                st_cell.fill = fill_present
            elif st == "late":
                st_cell.fill = fill_late
            else:
                st_cell.fill = fill_absent
            st_cell.alignment = Alignment(horizontal="center")

            ws.cell(row=row_idx, column=5, value=f"{round(rec.get('verification_score', 0.0) * 100, 1)}%")
            ws.cell(row=row_idx, column=6, value=rec.get("timestamp", "-"))

            for col_num in range(1, 7):
                ws.cell(row=row_idx, column=col_num).border = thin_border

            row_idx += 1

        # Adjust column widths
        col_widths = [6, 18, 30, 14, 20, 24]
        for idx, width in enumerate(col_widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = width

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

report_generator = ReportGenerator()

