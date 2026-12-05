from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from logger_config import setup_logger

logger = setup_logger("inventory-service")
app = FastAPI(title="Inventory Service")

# In-memory хранилище доступности
# item_id -> список занятых дат (упрощенно)
inventory_db = {
    "1": ["2026-12-10", "2026-12-11"],
    "2": []
}

class AvailabilityRequest(BaseModel):
    item_id: str
    start_date: str
    end_date: str

@app.post("/internal/v1/inventory/check")
def check_availability(req: AvailabilityRequest):
    logger.info(f"Проверка доступности для {req.item_id} с {req.start_date} по {req.end_date}")
    if req.item_id not in inventory_db:
        raise HTTPException(status_code=404, detail="Item not found in inventory")
    
    booked_dates = inventory_db[req.item_id]
    # Упрощенная проверка: если start_date занята, возвращаем false
    if req.start_date in booked_dates:
        logger.warning(f"Снаряжение {req.item_id} недоступно на {req.start_date}")
        return {"available": False, "reason": "Already booked"}
    
    return {"available": True}

@app.post("/internal/v1/inventory/reserve")
def reserve_item(req: AvailabilityRequest):
    logger.info(f"Резервирование {req.item_id} на {req.start_date}")
    # Имитация резервирования
    if req.item_id in inventory_db:
        inventory_db[req.item_id].append(req.start_date)
    return {"status": "reserved"}
