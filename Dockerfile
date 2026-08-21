FROM --platform=linux/amd64 python:3.13-slim

RUN groupadd --gid 2000 app \
    && useradd --uid 1000 --gid 2000 --create-home --shell /bin/sh app

WORKDIR /home/app

COPY --chown=1000:2000 requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=1000:2000 . .

USER 1000
EXPOSE 8080

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--threads", "4", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
