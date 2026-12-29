FROM python:3.12-slim
WORKDIR /srv
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
COPY data/ data/
CMD ["sh", "-c", "python -m app.etl && python -m app.rag && uvicorn app.main:app --host 0.0.0.0"]
