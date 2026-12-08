
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


class IncomePDFGenerator:

    def __init__(self):
        pass

    def generate(self, report, filepath):

        from_date = report["from_date"]
        to_date = report["to_date"]

        document = SimpleDocTemplate(
            filepath,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=colors.HexColor("#17243A"),
            alignment=TA_CENTER,
            spaceAfter=6
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER
        )

        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=colors.HexColor("#17243A"),
            spaceBefore=12,
            spaceAfter=8
        )

        story = []

        # Report heading
        story.append(
            Paragraph(
                "ABC VEHICLE RENTAL MANAGEMENT SYSTEM",
                title_style
            )
        )

        story.append(
            Paragraph(
                "INCOME REPORT",
                heading_style
            )
        )

        story.append(
            Paragraph(
                f"Reporting Period: {from_date} to {to_date}",
                subtitle_style
            )
        )

        story.append(Spacer(1, 8 * mm))

        # Income summary
        summary_data = [
            ["INCOME SUMMARY", "AMOUNT"],
            [
                "Rental Income",
                f"LKR {report['total_rental_income']:,.2f}"
            ],
            [
                "Late Fee Income",
                f"LKR {report['total_late_fee']:,.2f}"
            ],
            [
                "TOTAL INCOME",
                f"LKR {report['total_income']:,.2f}"
            ],
            [
                "Completed Rentals",
                str(report["total_transactions"])
            ]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[90 * mm, 55 * mm]
        )

        summary_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#17243A")),
                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.white),
                ("FONTNAME", (0, 0), (-1, 0),
                 "Helvetica-Bold"),
                ("BACKGROUND", (0, 3), (-1, 3),
                 colors.HexColor("#DCEAFE")),
                ("FONTNAME", (0, 3), (-1, 3),
                 "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1),
                 0.5, colors.HexColor("#D5DCE5")),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("PADDING", (0, 0), (-1, -1), 9)
            ])
        )

        story.append(summary_table)
        story.append(Spacer(1, 10 * mm))

        # Transaction details
        story.append(
            Paragraph(
                "INCOME TRANSACTION DETAILS",
                heading_style
            )
        )

        table_data = [[
            "Rental ID",
            "Customer",
            "Vehicle",
            "Registration",
            "Return Date",
            "Rental Income",
            "Late Fee",
            "Total"
        ]]

        for item in report["transactions"]:

            table_data.append([
                item["rental_id"],
                item["customer_name"],
                item["vehicle_model"],
                item["registration_number"],
                item["actual_return_date"],
                f"{item['rental_income']:,.2f}",
                f"{item['late_fee']:,.2f}",
                f"{item['total_income']:,.2f}"
            ])

        if not report["transactions"]:
            table_data.append([
                "No completed rental transactions found",
                "", "", "", "", "", "", ""
            ])

        transaction_table = Table(
            table_data,
            colWidths=[
                22 * mm,
                34 * mm,
                30 * mm,
                25 * mm,
                25 * mm,
                27 * mm,
                23 * mm,
                25 * mm
            ],
            repeatRows=1
        )

        transaction_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#2864D7")),
                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.white),
                ("FONTNAME", (0, 0), (-1, 0),
                 "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1),
                 0.4, colors.HexColor("#D5DCE5")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [
                     colors.white,
                     colors.HexColor("#F4F6FA")
                 ]),
                ("ALIGN", (5, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6)
            ])
        )

        story.append(transaction_table)
        story.append(Spacer(1, 12 * mm))

        # Footer
        generated_at = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        story.append(
            Paragraph(
                f"Generated on: {generated_at}",
                subtitle_style
            )
        )

        story.append(
            Paragraph(
                "ABC Vehicle Rental Management System | "
                "Confidential Business Report",
                subtitle_style
            )
        )

        document.build(story)

        return filepath
