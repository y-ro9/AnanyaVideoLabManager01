import os
import subprocess
import platform
from datetime import datetime
from database import get_connection
from utils.helpers import format_currency, format_date_display, show_message

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                     TableStyle, HRFlowable, Image)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

MAROON_RL = colors.HexColor("#B71C1C")
GOLD_RL = colors.HexColor("#D4AF37")
DARK_RL = colors.HexColor("#1C1C1C")
LIGHT_BG = colors.HexColor("#FFF8E1")
GREY_BG = colors.HexColor("#F5F5F5")
WHITE_RL = colors.white


def generate_receipt(parent, booking_db_id):
    if not REPORTLAB_OK:
        show_message(parent, "Error", "ReportLab not installed. Run: pip install reportlab", "error")
        return

    conn = get_connection()
    b = conn.execute("""
        SELECT b.*, c.full_name, c.primary_phone, c.alternate_phone,
               c.email, c.address
        FROM bookings b JOIN customers c ON b.customer_id = c.id
        WHERE b.id = ?
    """, (booking_db_id,)).fetchone()

    if not b:
        conn.close()
        show_message(parent, "Error", "Booking not found.", "error")
        return

    settings = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings").fetchall()}
    sub_events = conn.execute(
        "SELECT * FROM sub_events WHERE booking_id = ? ORDER BY id", (booking_db_id,)).fetchall()

    all_services = {}
    for se in sub_events:
        svcs = conn.execute(
            "SELECT * FROM booking_services WHERE sub_event_id = ? ORDER BY id", (se["id"],)).fetchall()
        all_services[se["id"]] = svcs
    conn.close()

    # Output file
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "receipts")
    os.makedirs(out_dir, exist_ok=True)
    filename = f"Receipt_{b['booking_id']}.pdf"
    filepath = os.path.join(out_dir, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                             leftMargin=15*mm, rightMargin=15*mm,
                             topMargin=12*mm, bottomMargin=12*mm)
    story = []
    styles = getSampleStyleSheet()

    def style(name, **kwargs):
        base = styles["Normal"].clone(name)
        for k, v in kwargs.items():
            setattr(base, k, v)
        return base

    # ── Header ──────────────────────────────────────────────────────
    biz_name = settings.get("business_name", "Ananya Video Mixing Lab")
    biz_addr = settings.get("address", "Munger, Bihar")
    biz_phone = settings.get("phone", "9204679011")
    biz_email = settings.get("email", "")
    biz_tag = settings.get("tagline", "Professional Videography & Photography Services")
    logo_path = settings.get("logo_path", "")

    header_data = []

    # Logo column
    logo_cell = ""
    if logo_path and os.path.exists(logo_path):
        try:
            logo_cell = Image(logo_path, width=22*mm, height=22*mm)
        except:
            logo_cell = ""

    name_style = style("BizName", fontSize=20, fontName="Helvetica-Bold",
                        textColor=MAROON_RL, alignment=TA_CENTER, spaceAfter=2)
    tag_style = style("BizTag", fontSize=10, fontName="Helvetica",
                       textColor=GOLD_RL, alignment=TA_CENTER, spaceAfter=2)
    addr_style = style("BizAddr", fontSize=9, fontName="Helvetica",
                        textColor=DARK_RL, alignment=TA_CENTER)

    biz_col = [
        Paragraph(biz_name, name_style),
        Paragraph(biz_tag, tag_style),
        Paragraph(f"📍 {biz_addr}  |  📞 {biz_phone}" + (f"  |  ✉ {biz_email}" if biz_email else ""), addr_style),
    ]

    if logo_cell:
        header_data = [[logo_cell, biz_col, ""]]
        col_widths = [25*mm, 130*mm, 25*mm]
    else:
        header_data = [[biz_col]]
        col_widths = [180*mm]

    header_tbl = Table(header_data, colWidths=col_widths)
    header_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    story.append(header_tbl)

    # Divider
    story.append(Spacer(1, 3*mm))
    story.append(HRFlowable(width="100%", thickness=2, color=MAROON_RL))
    story.append(Spacer(1, 1*mm))
    story.append(HRFlowable(width="100%", thickness=1, color=GOLD_RL))
    story.append(Spacer(1, 3*mm))

    # Receipt title
    receipt_title_style = style("ReceiptTitle", fontSize=14, fontName="Helvetica-Bold",
                                 textColor=WHITE_RL, alignment=TA_CENTER, spaceAfter=0)
    title_tbl = Table([[Paragraph("SERVICE RECEIPT / INVOICE", receipt_title_style)]],
                       colWidths=[180*mm])
    title_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MAROON_RL),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 4*mm))

    # Booking & Customer info
    info_style = style("Info", fontSize=9, fontName="Helvetica", textColor=DARK_RL)
    bold_style = style("Bold", fontSize=9, fontName="Helvetica-Bold", textColor=DARK_RL)
    lbl_style = style("Lbl", fontSize=9, fontName="Helvetica-Bold", textColor=MAROON_RL)

    info_data = [
        [Paragraph("BOOKING DETAILS", lbl_style), "", Paragraph("CUSTOMER DETAILS", lbl_style), ""],
        [Paragraph("Booking ID:", bold_style), Paragraph(b["booking_id"], info_style),
         Paragraph("Name:", bold_style), Paragraph(b["full_name"], info_style)],
        [Paragraph("Booking Date:", bold_style), Paragraph(format_date_display(b["booking_date"]), info_style),
         Paragraph("Phone:", bold_style), Paragraph(b["primary_phone"], info_style)],
        [Paragraph("Status:", bold_style), Paragraph(b["status"], info_style),
         Paragraph("Alt Phone:", bold_style), Paragraph(b["alternate_phone"] or "-", info_style)],
        [Paragraph("Receipt Date:", bold_style), Paragraph(datetime.now().strftime("%d %b %Y"), info_style),
         Paragraph("Address:", bold_style), Paragraph(b["address"] or "-", info_style)],
    ]
    if b["email"]:
        info_data.append([Paragraph("", info_style), "",
                          Paragraph("Email:", bold_style), Paragraph(b["email"], info_style)])

    info_tbl = Table(info_data, colWidths=[35*mm, 55*mm, 35*mm, 55*mm])
    info_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (1, 0), GREY_BG),
        ("BACKGROUND", (2, 0), (3, 0), GREY_BG),
        ("SPAN", (0, 0), (1, 0)),
        ("SPAN", (2, 0), (3, 0)),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E0E0E0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(info_tbl)
    story.append(Spacer(1, 4*mm))

    # Events & Services
    for se in sub_events:
        svcs = all_services.get(se["id"], [])

        # Event header
        ev_hdr_style = style("EvHdr", fontSize=10, fontName="Helvetica-Bold",
                              textColor=WHITE_RL)
        ev_info = f"{se['event_type']}"
        if se["event_date"]:
            ev_info += f"  |  📅 {format_date_display(se['event_date'])}"
        if se["venue"]:
            ev_info += f"  |  📍 {se['venue']}"
        if se["start_time"] and se["end_time"]:
            ev_info += f"  |  ⏰ {se['start_time']} – {se['end_time']}"

        ev_hdr_tbl = Table([[Paragraph(ev_info, ev_hdr_style)]], colWidths=[180*mm])
        ev_hdr_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#4A0000")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(ev_hdr_tbl)

        # Services table
        svc_header = [
            Paragraph("Service / Item", style("SH", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE_RL)),
            Paragraph("Qty", style("SH2", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE_RL, alignment=TA_CENTER)),
            Paragraph("Rate (₹)", style("SH3", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE_RL, alignment=TA_RIGHT)),
            Paragraph("Amount (₹)", style("SH4", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE_RL, alignment=TA_RIGHT)),
        ]
        svc_rows = [svc_header]

        for svc in svcs:
            svc_name = svc["service_name"]
            if svc["is_karizma"] and svc["karizma_pages"]:
                svc_name += (f"\n  (Pages: {svc['karizma_pages']}, "
                             f"Photos/Page: {svc['karizma_photos_per_page']}, "
                             f"Type: {svc['karizma_page_type']}, "
                             f"₹{svc['karizma_price_per_page']}/page)")
            svc_rows.append([
                Paragraph(svc_name, style("SI", fontSize=9, fontName="Helvetica", textColor=DARK_RL)),
                Paragraph(str(int(svc["quantity"])), style("SIc", fontSize=9, fontName="Helvetica",
                          textColor=DARK_RL, alignment=TA_CENTER)),
                Paragraph(f"{svc['rate']:,.0f}", style("SIr", fontSize=9, fontName="Helvetica",
                          textColor=DARK_RL, alignment=TA_RIGHT)),
                Paragraph(f"{svc['subtotal']:,.0f}", style("SIa", fontSize=9, fontName="Helvetica-Bold",
                          textColor=DARK_RL, alignment=TA_RIGHT)),
            ])

        se_total = sum(s["subtotal"] for s in svcs)
        svc_rows.append([
            Paragraph("", info_style), "",
            Paragraph("Sub-Event Total:", style("STL", fontSize=9, fontName="Helvetica-Bold",
                      textColor=MAROON_RL, alignment=TA_RIGHT)),
            Paragraph(f"{se_total:,.0f}", style("STA", fontSize=10, fontName="Helvetica-Bold",
                      textColor=MAROON_RL, alignment=TA_RIGHT)),
        ])

        svc_tbl = Table(svc_rows, colWidths=[95*mm, 20*mm, 35*mm, 30*mm])
        svc_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), MAROON_RL),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE_RL, GREY_BG]),
            ("BACKGROUND", (0, -1), (-1, -1), LIGHT_BG),
            ("GRID", (0, 0), (-1, -2), 0.5, colors.HexColor("#E0E0E0")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("SPAN", (0, -1), (1, -1)),
        ]))
        story.append(svc_tbl)
        story.append(Spacer(1, 3*mm))

    # Grand total
    story.append(HRFlowable(width="100%", thickness=1, color=MAROON_RL))
    story.append(Spacer(1, 2*mm))

    total_data = [
        [Paragraph("Grand Total:", style("GT", fontSize=12, fontName="Helvetica-Bold",
                   textColor=DARK_RL, alignment=TA_RIGHT)),
         Paragraph(f"Rs. {b['total_amount']:,.0f}", style("GTV", fontSize=13, fontName="Helvetica-Bold",
                   textColor=MAROON_RL, alignment=TA_RIGHT))],
        [Paragraph("Advance Paid:", style("AP", fontSize=11, fontName="Helvetica-Bold",
                   textColor=colors.HexColor("#2E7D32"), alignment=TA_RIGHT)),
         Paragraph(f"Rs. {b['advance_paid']:,.0f}", style("APV", fontSize=11, fontName="Helvetica-Bold",
                   textColor=colors.HexColor("#2E7D32"), alignment=TA_RIGHT))],
        [Paragraph("Balance Due:", style("BD", fontSize=12, fontName="Helvetica-Bold",
                   textColor=colors.HexColor("#E65100"), alignment=TA_RIGHT)),
         Paragraph(f"Rs. {b['balance']:,.0f}", style("BDV", fontSize=13, fontName="Helvetica-Bold",
                   textColor=colors.HexColor("#E65100"), alignment=TA_RIGHT))],
    ]
    total_tbl = Table(total_data, colWidths=[140*mm, 40*mm])
    total_tbl.setStyle(TableStyle([
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BG),
        ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#FFF3E0")),
    ]))
    story.append(total_tbl)
    story.append(Spacer(1, 4*mm))

    # Remarks
    if b["remarks"]:
        story.append(Paragraph(f"<b>Remarks:</b> {b['remarks']}",
                               style("Rem", fontSize=9, fontName="Helvetica",
                                     textColor=DARK_RL)))
        story.append(Spacer(1, 3*mm))

    # Footer
    story.append(HRFlowable(width="100%", thickness=1, color=GOLD_RL))
    story.append(Spacer(1, 2*mm))
    footer_style = style("Footer", fontSize=9, fontName="Helvetica",
                          textColor=colors.HexColor("#555555"), alignment=TA_CENTER)
    thank_style = style("Thank", fontSize=11, fontName="Helvetica-Bold",
                         textColor=MAROON_RL, alignment=TA_CENTER)
    story.append(Paragraph("Thank you for choosing Ananya Video Mixing Lab!", thank_style))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        f"For queries, contact us at: 📞 {biz_phone}  |  📍 {biz_addr}",
        footer_style))
    story.append(Spacer(1, 1*mm))
    story.append(Paragraph(
        "We capture your precious moments with love and professionalism. 🎬📸",
        footer_style))

    doc.build(story)

    # Open the PDF
    try:
        if platform.system() == "Windows":
            os.startfile(filepath)
        elif platform.system() == "Darwin":
            subprocess.run(["open", filepath])
        else:
            subprocess.run(["xdg-open", filepath])
    except:
        pass

    show_message(parent, "Receipt Generated",
                 f"Receipt saved as:\n{filename}\n\nOpening PDF...", "success")
