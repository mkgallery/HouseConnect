from html import escape
from io import BytesIO
from pathlib import Path

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


FONT_DIR = Path(reportlab.__file__).parent / "fonts"
pdfmetrics.registerFont(TTFont("HouseConnect", str(FONT_DIR / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("HouseConnect-Bold", str(FONT_DIR / "VeraBd.ttf")))


def _safe_text(value):
    return escape(str(value or "—")).replace("\n", "<br/>")


def _footer(canvas, document):
    canvas.saveState()
    canvas.setFont("HouseConnect", 8)
    canvas.setFillColor(colors.HexColor("#59645f"))
    canvas.drawString(18 * mm, 12 * mm, "HouseConnect · Masharti yaliyowekwa na mwenye nyumba")
    canvas.drawRightString(192 * mm, 12 * mm, f"Page / Ukurasa {document.page}")
    canvas.restoreState()


def build_rental_contract_pdf(contract):
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title=f"Rental contract {contract.house_number} {contract.room_number}",
        author="HouseConnect",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ContractTitle",
        parent=styles["Title"],
        fontName="HouseConnect-Bold",
        fontSize=17,
        leading=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#146b57"),
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name="ContractSection",
        parent=styles["Heading2"],
        fontName="HouseConnect-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#146b57"),
        spaceBefore=10,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="ContractBody",
        parent=styles["BodyText"],
        fontName="HouseConnect",
        fontSize=9,
        leading=13,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="ContractNote",
        parent=styles["BodyText"],
        fontName="HouseConnect",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#59645f"),
        spaceBefore=12,
    ))

    story = [
        Paragraph("HOUSE RENTAL CONTRACT<br/>MKATABA WA UPANGAJI NYUMBA", styles["ContractTitle"]),
        Paragraph(
            "This document records the property, rent, and terms supplied by the owner and agreed by the parties. "
            "Review the details before signing. HouseConnect does not provide legal advice.<br/>"
            "Hati hii inaonyesha nyumba, kodi na masharti yaliyowekwa na mwenye nyumba na kukubaliwa na wahusika. "
            "Kagua maelezo kabla ya kusaini. HouseConnect haitoi ushauri wa kisheria.",
            styles["ContractNote"],
        ),
        Paragraph("PARTIES / WAHUSIKA", styles["ContractSection"]),
    ]

    fields = [
        ("Owner / Mwenye nyumba", contract.owner_name),
        ("Owner phone / Simu ya mwenye nyumba", contract.owner_phone),
        ("Renter / Mpangaji", contract.renter_name),
        ("Renter phone / Simu ya mpangaji", contract.renter_phone),
        ("House number / Namba ya nyumba", contract.house_number),
        ("House / Nyumba", contract.house_title),
        ("Area / Eneo", contract.house_area),
        ("Address / Anwani", contract.house_address),
        ("Room / Chumba", f"{contract.room_number} — {contract.room_type}"),
        ("Monthly rent / Kodi ya mwezi", f"TSh {contract.monthly_rent}"),
        ("Deposit / Amana", f"TSh {contract.deposit_amount}"),
        ("Issue date / Tarehe ya kutolewa", contract.issued_at.strftime("%d/%m/%Y")),
        ("Move-in date / Tarehe ya kuhamia", contract.move_in_date.strftime("%d/%m/%Y")),
        ("Lease duration / Muda wa upangaji", contract.lease_duration),
        ("Rent due / Siku ya kulipa kodi kila mwezi", f"Day {contract.payment_due_day} / Tarehe {contract.payment_due_day}"),
    ]
    for label, value in fields:
        story.append(Paragraph(f"<b>{label}:</b> {_safe_text(value)}", styles["ContractBody"]))

    sections = [
        ("HOUSE RULES / KANUNI ZA NYUMBA", contract.house_rules),
        ("RENTER RESPONSIBILITIES — DO / WAJIBU WA MPANGAJI", contract.renter_dos),
        ("RENTER RESTRICTIONS — DON'T / MAMBO YASIYORUHUSIWA KWA MPANGAJI", contract.renter_donts),
        ("OWNER RESPONSIBILITIES — DO / WAJIBU WA MWENYE NYUMBA", contract.owner_dos),
        ("OWNER RESTRICTIONS — DON'T / MAMBO YASIYORUHUSIWA KWA MWENYE NYUMBA", contract.owner_donts),
    ]
    for heading, text in sections:
        story.append(Paragraph(heading, styles["ContractSection"]))
        story.append(Paragraph(_safe_text(text), styles["ContractBody"]))

    story.extend([
        Spacer(1, 16),
        Paragraph("SIGNATURES / SAINI", styles["ContractSection"]),
        Paragraph("Renter signature / Saini ya mpangaji: ____________________________    Date / Tarehe: ______________", styles["ContractBody"]),
        Paragraph("Owner signature / Saini ya mwenye nyumba: ________________________    Date / Tarehe: ______________", styles["ContractBody"]),
    ])
    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
    buffer.seek(0)
    return buffer
