
FROM python:3.11-slim-trixie

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends --fix-missing \
    ca-certificates \
    ffmpeg \
    aria2 \
    git \
    curl \
    gcc \
    libc6-dev && \
    command -v ffmpeg && \
    command -v ffprobe && \
    ffmpeg -version && \
    ffprobe -version && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app/

COPY requirements.txt .

RUN pip3 install --upgrade pip && \
    pip3 install --upgrade -r requirements.txt

COPY . .

CMD ["bash", "start"]
