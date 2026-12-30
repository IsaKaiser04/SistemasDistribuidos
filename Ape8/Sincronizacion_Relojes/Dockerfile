FROM python:3.11-slim
# iproute2: demoras de red (tc). iputils-ping: ping. tcpdump: capturas .pcap para Wireshark
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping tcpdump \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY *.py ./
