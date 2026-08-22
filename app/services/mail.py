import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from uuid import uuid4

from fpdf import FPDF

from app.config import settings
from app.schemas.bookings import TicketSchema


def create_message(ticket_data: TicketSchema) -> MIMEMultipart:
    msg = MIMEMultipart()

    msg["Subject"] = "Booking Notification"
    msg["From"] = settings.SMTP_LOGIN
    msg["To"] = ticket_data.usermail
    text = f"You successfully booked {ticket_data.room_name}"
    msg.attach(MIMEText(text))

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    pdf.write_html(f"""
        <section>
            <h1>Incredible Booking Service</h1>
            <p>Guest email: {ticket_data.usermail}</p>
            <p>Booked room: {ticket_data.room_name}</p>
            <p>Room id: {ticket_data.room_id}</p>
            <p>Guests count: {ticket_data.guests_count}</p>
            <p>Check in date: {ticket_data.check_in_time.strftime("%A, %d. %B %Y %I:%M%p")}</p>
            <p>Check out date: {ticket_data.check_out_time.strftime("%A, %d. %B %Y %I:%M%p")}</p>
        </section>
    """)

    part = MIMEBase("application", "octet-stream")
    part.set_payload(pdf.output())
    filename = uuid4()
    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f"attachment; filename={filename}.pdf",
    )
    msg.attach(part)

    return msg


def notificate_user(ticked_data: TicketSchema):
    message = create_message(ticked_data)

    with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as s:
        s.login(settings.SMTP_LOGIN, settings.SMTP_PASSWORD)
        s.sendmail(settings.SMTP_LOGIN, ticked_data.usermail, message.as_string())
