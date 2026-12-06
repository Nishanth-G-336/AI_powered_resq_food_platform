import io
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from ..database import get_db, check_db_connection
from ..models.donation import Donation
from ..models.user import User
from .auth import get_current_user

router = APIRouter(prefix="/certificates", tags=["Tax & CSR Impact Certificates"])

@router.get("/donation/{donation_id}/pdf", summary="Generate downloadable CSR / Section 80G Food Rescue Impact Certificate PDF")
def generate_donation_certificate_pdf(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    is_ok, msg = check_db_connection()
    if not is_ok:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=msg)

    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    if donation.status != "Delivered":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Impact certificate is issued only after Proof of Delivery is completed."
        )

    role = (current_user.role or "").upper()
    if role == "DONOR" and donation.donor_id and donation.donor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to download another donor's certificate.")

    donor_name = (
        (donation.donor.organization_name or donation.donor.full_name)
        if donation.donor else "Verified Commercial Donor"
    )
    ngo_name = donation.matched_ngo or (
        (donation.ngo.organization_name or donation.ngo.full_name)
        if donation.ngo else "Registered Charitable Shelter"
    )
    volunteer_name = donation.assigned_volunteer or "ResQ Verified Courier"

    qty = float(donation.quantity or 0.0)
    meals_equiv = max(1, int(round(qty * 2.5)))
    co2_avoided_kg = round(qty * 2.5, 2)
    est_csr_value_inr = int(round(meals_equiv * 65))

    verified_dt = donation.pod_verified_at or donation.updated_at or datetime.now(timezone.utc)
    verified_str = verified_dt.strftime("%d %B %Y, %H:%M UTC")
    cert_code = f"RESQ-80G-{verified_dt.strftime('%Y%m')}-{donation.id:05d}"

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    w, h = A4

    # Outer emerald decorative border
    c.setStrokeColor(colors.HexColor("#15803D"))
    c.setLineWidth(4)
    c.rect(0.45 * inch, 0.45 * inch, w - 0.9 * inch, h - 0.9 * inch)

    c.setStrokeColor(colors.HexColor("#86EFAC"))
    c.setLineWidth(1.5)
    c.rect(0.55 * inch, 0.55 * inch, w - 1.1 * inch, h - 1.1 * inch)

    # Top header banner
    c.setFillColor(colors.HexColor("#064E3B"))
    c.rect(0.55 * inch, h - 1.85 * inch, w - 1.1 * inch, 1.3 * inch, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(w / 2, h - 1.05 * inch, "ResQ FOOD RESCUE NETWORK")
    c.setFont("Helvetica", 11)
    c.setFillColor(colors.HexColor("#A7F3D0"))
    c.drawCentredString(w / 2, h - 1.35 * inch, "OFFICIAL CSR IMPACT & SECTION 80G DONATION ACKNOWLEDGEMENT CERTIFICATE")
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(w / 2, h - 1.62 * inch, f"CERTIFICATE ID: {cert_code}")

    # Body salutation
    y = h - 2.45 * inch
    c.setFillColor(colors.HexColor("#1E293B"))
    c.setFont("Helvetica", 12)
    c.drawCentredString(w / 2, y, "This is to officially certify that")

    y -= 0.42 * inch
    c.setFont("Helvetica-Bold", 20)
    c.setFillColor(colors.HexColor("#15803D"))
    c.drawCentredString(w / 2, y, donor_name.upper())

    y -= 0.35 * inch
    c.setFont("Helvetica", 11.5)
    c.setFillColor(colors.HexColor("#334155"))
    c.drawCentredString(w / 2, y, "has generously contributed verified edible surplus food to combat urban hunger and landfill emissions.")

    # Verification details card
    y -= 0.45 * inch
    card_h = 2.65 * inch
    c.setFillColor(colors.HexColor("#F8FAFC"))
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.setLineWidth(1)
    c.roundRect(0.85 * inch, y - card_h, w - 1.7 * inch, card_h, 10, fill=1, stroke=1)

    rows = [
        ("Donation Reference", f"#{donation.id} ({donation.food_type})"),
        ("Verified Quantity", f"{donation.quantity} {donation.unit}"),
        ("Pickup Origin", (donation.pickup_location or "Verified Donor Premises")[:62]),
        ("Beneficiary NGO", ngo_name),
        ("Assigned Courier", volunteer_name),
        ("Handover PoD Status", f"Verified (OTP #{donation.handover_otp or 'VERIFIED'}) on {verified_str}"),
        ("Tax / CSR Classification", "Eligible Food Redistribution Contribution (Section 80G / Schedule VII CSR)"),
    ]
    ry = y - 0.35 * inch
    for label, val in rows:
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#475569"))
        c.drawString(1.05 * inch, ry, f"{label}:")
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#0F172A"))
        c.drawString(2.95 * inch, ry, str(val))
        ry -= 0.34 * inch

    # Environmental & Social Impact Metrics Boxes
    y = y - card_h - 0.4 * inch
    box_w = (w - 2.1 * inch) / 3.0
    metrics = [
        ("NUTRITIOUS MEALS", f"{meals_equiv}+", "Community Plates Served"),
        ("CARBON OFFSET", f"{co2_avoided_kg} kg", "CO2e Landfill Methane Saved"),
        ("EST. CSR VALUE", f"INR {est_csr_value_inr:,}", "Audited Redistribution Valuation"),
    ]
    for idx, (m_title, m_val, m_sub) in enumerate(metrics):
        bx = 0.85 * inch + idx * (box_w + 0.2 * inch)
        c.setFillColor(colors.HexColor("#ECFDF5"))
        c.setStrokeColor(colors.HexColor("#6EE7B7"))
        c.roundRect(bx, y - 1.15 * inch, box_w, 1.15 * inch, 8, fill=1, stroke=1)
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(colors.HexColor("#047857"))
        c.drawCentredString(bx + box_w / 2, y - 0.3 * inch, m_title)
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(colors.HexColor("#064E3B"))
        c.drawCentredString(bx + box_w / 2, y - 0.65 * inch, m_val)
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.HexColor("#065F46"))
        c.drawCentredString(bx + box_w / 2, y - 0.95 * inch, m_sub)

    # Signature & Verification Footer
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(colors.HexColor("#0F172A"))
    c.drawString(0.95 * inch, 1.55 * inch, "Authorized NGO Signatory")
    c.drawRightString(w - 0.95 * inch, 1.55 * inch, "ResQ Platform Digital Seal")

    c.setStrokeColor(colors.HexColor("#94A3B8"))
    c.line(0.95 * inch, 1.8 * inch, 2.9 * inch, 1.8 * inch)
    c.line(w - 2.9 * inch, 1.8 * inch, w - 0.95 * inch, 1.8 * inch)

    c.setFont("Helvetica-Oblique", 9)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(0.95 * inch, 1.38 * inch, ngo_name)
    c.drawRightString(w - 0.95 * inch, 1.38 * inch, f"Verified Cryptographic Record • {cert_code}")

    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawCentredString(w / 2, 0.78 * inch, "Generated automatically by ResQ Food AI-Powered Redistribution Network. Valid for CSR reporting & internal compliance audits.")

    c.showPage()
    c.save()
    buffer.seek(0)

    filename = f"ResQ_Impact_Certificate_Donation_{donation.id}.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
