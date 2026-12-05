from fastapi import FastAPI, Request
import httpx
from logger_config import setup_logger

logger = setup_logger("api-gateway")
app = FastAPI(title="API Gateway")

BOOKING_URL = "http://localhost:8003"
CATALOG_URL = "http://localhost:8001"

@app.get("/api/v1/catalog")
async def proxy_catalog():
    logger.info("Gateway: проксирование запроса в Catalog")
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{CATALOG_URL}/api/v1/catalog")
        return resp.json()

@app.post("/api/v1/bookings")
async def proxy_create_booking(request: Request):
    logger.info("Gateway: проксирование запроса в Booking")
    body = await request.json()
    headers = dict(request.headers)
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{BOOKING_URL}/api/v1/bookings", json=body, headers=headers)
        return resp.json()
