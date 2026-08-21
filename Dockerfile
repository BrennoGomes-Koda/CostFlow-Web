FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY routes ./routes
COPY services ./services
COPY templates ./templates
COPY static ./static

# MDP requires containers to run as a non-root numeric user
RUN useradd --uid 10001 --create-home appuser \
    && chown -R 10001:10001 /app

USER 10001

EXPOSE 8080

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]
