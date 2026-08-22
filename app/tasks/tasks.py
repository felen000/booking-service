from app.schemas.bookings import TicketSchema
from app.tasks.celery import app


@app.task
def notification_task(ticket_data: dict):
    from app.services.mail import notificate_user

    notificate_user(TicketSchema.model_validate(ticket_data))
