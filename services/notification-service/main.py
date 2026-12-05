from fastapi import FastAPI
from pydantic import BaseModel
from logger_config import setup_logger

logger = setup_logger("notification-service")
app = FastAPI(title="Notification Service")

notifications_db = []

class Event(BaseModel):
    eventId: str
    eventType: str
    payload: dict

@app.post("/internal/v1/events/booking-created")
def handle_booking_created(event: Event):
    logger.info(f"Получено асинхронное событие: {event.eventType} (ID: {event.eventId})")
    # Имитация отправки в Telegram
    logger.info(f"[TELEGRAM MOCK] Клиенту отправлено уведомление о брони {event.payload['id']} на сумму {event.payload['total_price']}")
    notifications_db.append(event.dict())
    return {"status": "processed"}
