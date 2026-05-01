FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .

CMD pytest -v -m smoke --alluredir=allure-results && pytest -v -m regression --alluredir=allure-results