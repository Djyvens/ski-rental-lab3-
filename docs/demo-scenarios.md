# Демонстрация сценариев (Лабораторная №4)

## Стек
Python 3.11, FastAPI, Uvicorn. Логирование через встроенный модуль `logging`.
Взаимодействие через API Gateway. Брокер сообщений заменен на HTTP-мок.

## Реализованные сервисы
1. `gateway` (порт 8000) - маршрутизация.
2. `catalog-service` (порт 8001) - каталог.
3. `inventory-service` (порт 8002) - проверка доступности.
4. `booking-service` (порт 8003) - создание броней (Сага).
5. `notification-service` (порт 8004) - уведомления (мок Telegram).

## Взаимодействия
* **Синхронные (3):**
  1. `booking -> catalog` (GET /internal/v1/items/{id})
  2. `booking -> inventory` (POST /internal/v1/inventory/check)
  3. `booking -> inventory` (POST /internal/v1/inventory/reserve)
* **Асинхронные (1, сымитировано HTTP-вызовом):**
  1. `booking -> notification` (POST /internal/v1/events/booking-created)

## Сценарий 1: Успешное бронирование (Happy Path)
1. Клиент отправляет POST `/api/v1/bookings` через Postman (заголовок `Idempotency-Key: test-key-123`).
2. Gateway перенаправляет в Booking.
3. Booking дергает Catalog (получает цену), затем Inventory (проверяет и резервирует даты).
4. Booking создает запись и отвечает `201 Created`.
5. Booking асинхронно отправляет событие в Notification.
6. Notification пишет лог `[TELEGRAM MOCK]`.

## Сценарий 2: Сбой (Снаряжение недоступно)
1. Клиент отправляет POST `/api/v1/bookings` на дату `2026-12-10` (занята).
2. Booking дергает Inventory.
3. Inventory возвращает `{"available": false}`.
4. Booking возвращает клиенту `409 Conflict`.
5. В логах Booking: `WARNING: Снаряжение недоступно...`. 
6. Событие в Notification не отправляется.

## Логирование
В каждом сервисе настроен логгер. Пример из `booking-service`:
`2026-12-05 12:00:00,123 - booking-service - INFO - Синхронный вызов Inventory`
