FROM python:3.9-slim

WORKDIR /app

# Install system dependencies for OpenCV and building packages if needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 4005

ENV PORT=4005

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"]