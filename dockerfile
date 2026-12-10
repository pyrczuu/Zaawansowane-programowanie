FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Unbuffered output so print/log lines show up in `docker logs` immediately
ENV PYTHONUNBUFFERED=1

CMD ["python", "consumer.py"]