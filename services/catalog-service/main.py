from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from logger_config import setup_logger

logger = setup_logger("catalog-service")
app = FastAPI(title="Catalog Service")

# In-memory хранилище
catalog_db: Dict[str, dict] = {
    "1": {"id": "1", "name": "Лыжи Rossignol", "price_per_day": 1500, "type": "ski"},
    "2": {"id": "2", "name": "Сноуборд Burton", "price_per_day": 2000, "type": "snowboard"}
}
pickup_points: Dict[str, dict] = {
    "p1": {"id": "p1", "name": "Пункт А (Центр)", "address": "ул. Ленина, 1"},
    "p2": {"id": "p2", "name": "Пункт Б (Склон)", "address": "Гора, 5"}
}

class Item(BaseModel):
    id: str
    name: str
    price_per_day: int
    type: str

@app.get("/api/v1/catalog", response_model=List[Item])
def get_catalog():
    logger.info("Запрос на получение каталога")
    return list(catalog_db.values())

@app.get("/api/v1/pickup-points")
def get_pickup_points():
    logger.info("Запрос на получение пунктов проката")
    return list(pickup_points.values())

@app.get("/internal/v1/items/{item_id}", response_model=Item)
def get_item(item_id: str):
    logger.info(f"Внутренний запрос на получение снаряжения {item_id}")
    if item_id not in catalog_db:
        logger.error(f"Снаряжение {item_id} не найдено")
        raise HTTPException(status_code=404, detail={"type": "not-found", "title": "Item not found"})
    return catalog_db[item_id]
