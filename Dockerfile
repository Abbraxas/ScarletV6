FROM nikolaik/python-nodejs:python3.11-nodejs20

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg aria2 git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app/

COPY . /app/

RUN python -m pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --upgrade -r requirements.txt

CMD ["bash", "start"]
