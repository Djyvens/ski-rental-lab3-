from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, Dict
import uuid
import httpx
import asyncio
from logger_config import setup_logger

logger = setup_logger("booking-service")
app = FastAPI(title="Booking Service")

# Хранилище броней
bookings_db: Dict[str, dict] = {}
# Хранилище идемпотентности (Key -> Booking ID)
idempotency_db: Dict[str, str] = {}

CATALOG_URL = "http://localhost:8001"
INVENTORY_URL = "http://localhost:8002"
NOTIFICATION_URL = "http://localhost:8004"

class BookingRequest(BaseModel):
    item_id: str
    pickup_point_id: str
    start_date: str
    end_date: str

@app.post("/api/v1/bookings", status_code=201)
async def create_booking(
    req: BookingRequest, 
    idempotency_key: str = Header(..., alias="Idempotency-Key")
):
    logger.info(f"Получен запрос на бронирование. Idempotency-Key: {idempotency_key}")
    
    # 1. Проверка идемпотентности
    if idempotency_key in idempotency_db:
        booking_id = idempotency_db[idempotency_key]
        logger.info(f"Повторный запрос. Возвращаем существующую бронь {booking_id}")
        return bookings_db[booking_id]

    # 2. Синхронный вызов Catalog (получение цены)
    async with httpx.AsyncClient() as client:
        try:
            logger.info(f"Синхронный вызов Catalog для item {req.item_id}")
            resp = await client.get(f"{CATALOG_URL}/internal/v1/items/{req.item_id}")
            if resp.status_code != 200:
                raise HTTPException(status_code=404, detail="Item not found")
            item_data = resp.json()
        except httpx.RequestError:
            logger.error("Catalog service недоступен")
            raise HTTPException(status_code=503, detail="Catalog service unavailable")

        # 3. Синхронный вызов Inventory (проверка доступности)
        try:
            logger.info(f"Синхронный вызов Inventory")
            inv_resp = await client.post(
                f"{INVENTORY_URL}/internal/v1/inventory/check",
                json={"item_id": req.item_id, "start_date": req.start_date, "end_date": req.end_date}
            )
            if not inv_resp.json().get("available"):
                logger.warning("Снаряжение недоступно на выбранные даты")
                raise HTTPException(status_code=409, detail="Item not available")
            
            # Резервируем (имитация)
            await client.post(
                f"{INVENTORY_URL}/internal/v1/inventory/reserve",
                json={"item_id": req.item_id, "start_date": req.start_date, "end_date": req.end_date}
            )
        except httpx.RequestError:
            logger.error("Inventory service недоступен")
            raise HTTPException(status_code=503, detail="Inventory service unavailable")

    # 4. Создание брони (локальная транзакция)
    booking_id = str(uuid.uuid4())
    total_price = item_data["price_per_day"] # Упрощенно, без учета кол-ва дней
    booking = {
        "id": booking_id,
        "status": "CONFIRMED",
        "item_id": req.item_id,
        "total_price": total_price,
        "start_date": req.start_date
    }
    bookings_db[booking_id] = booking
    idempotency_db[idempotency_key] = booking_id
    logger.info(f"Бронь {booking_id} успешно создана")

    # 5. Асинхронное событие (имитация через HTTP BackgroundTasks)
    asyncio.create_task(send_notification_event(booking))
    
    return booking

async def send_notification_event(booking: dict):
    logger.info(f"Отправка асинхронного события booking.created для {booking['id']}")
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                f"{NOTIFICATION_URL}/internal/v1/events/booking-created",
                json={
                    "eventId": str(uuid.uuid4()),
                    "eventType": "booking.created",
                    "payload": booking
                }
            )
            logger.info("Событие успешно отправлено")
        except httpx.RequestError:
            logger.error("Не удалось отправить событие в Notification Service (сервис недоступен)")

@app.get("/api/v1/bookings/{booking_id}")
def get_booking(booking_id: str):
    logger.info(f"Запрос статуса брони {booking_id}")
    if booking_id not in bookings_db:
        raise HTTPException(status_code=404, detail="Booking not found")
    return bookings_db[booking_id]
