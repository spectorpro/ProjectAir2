# Air Traffic Monitor

Проект собирает данные о самолётах из OpenSky Network, определяет их местоположение по странам и сохраняет в PostgreSQL.

## Требования

- Python 3.9+
- PostgreSQL
- Зависимости (см. requirements.txt)

## Установка

1. Клонируй репозиторий:
   ```bash
   git clone <url>
   cd air-traffic-monitor

2. Создай базу данных:
   ```bash
   createdb air_traffic
   или через psql: CREATE DATABASE air_traffic;

3. Примени схему:
   ```bash
   psql -d air_traffic -f schema.sql

4. Запусти проект:
   ```bash
   python main.py