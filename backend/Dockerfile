# ==========================================
# STAGE 1: Dependency Builder Layer
# ==========================================
FROM python:3.11-slim AS backend-builder

WORKDIR /app

# System dependencies install keen packages build karne ke liye
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Requirements ko v"wheels" (binary format) me compile karke cache folder me rakh diya
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# ==========================================
# STAGE 2: Final Slim Runtime Layer
# ==========================================
FROM python:3.11-slim

WORKDIR /app

# Pehli stage se pre-compiled wheels uthaye aur direct install kar diye
COPY --from=backend-builder /app/wheels /images/wheels
COPY requirements.txt .
RUN pip install --no-cache-dir /images/wheels/*

# Poora backend application code copy kiya
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]