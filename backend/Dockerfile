# ==========================================
# STAGE 1: Backend Builder
# ==========================================
FROM python:3.13-alpine AS backend-builder

WORKDIR /app

RUN apk add --no-cache build-base gcc musl-dev linux-headers
RUN pip install --upgrade pip setuptools wheel

COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt


# ==========================================
# STAGE 2: Hardened Runtime
# ==========================================
FROM python:3.13-alpine

WORKDIR /app

RUN apk update && apk upgrade --no-cache
RUN adduser -D appuser

# Correct context binding folder allocation
RUN mkdir -p /app/data/uploads && chown -R appuser:appuser /app/data

# Explicitly copy from backend-builder stage
COPY --from=backend-builder /wheels /wheels
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir /wheels/*

COPY . .
RUN chown -R appuser:appuser /app

USER appuser
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]