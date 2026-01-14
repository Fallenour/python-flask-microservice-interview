FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/srv

WORKDIR /srv

RUN apt-get update && apt-get install -y --no-install-recommends     curl   && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY examples ./examples
COPY tests ./tests
COPY gunicorn.conf.py .
COPY Makefile .
COPY README.md .

RUN mkdir -p /data/inbox /data/archive /data/failed /var/log/service

EXPOSE 8080

CMD ["gunicorn", "-c", "gunicorn.conf.py", "app.main:app"]
