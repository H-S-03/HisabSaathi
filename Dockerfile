FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
ENV PYTHONUNBUFFERED=1
ENV HISABSAATHI_DB=/app/data/hisabsaathi.db
CMD ["python", "app.py"]
