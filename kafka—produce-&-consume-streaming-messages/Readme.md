# Kafka Learn — Produce & Consume Streaming Messages

Stand up Apache Kafka with Docker Compose, then stream JSON messages between a Python producer and consumer on topic `sample-topic`.

## What this project does

Students practice:

- Running **Zookeeper + Kafka** via Docker Compose
- Creating a topic with `kafka-topics`
- Writing a **producer** that publishes JSON every second
- Writing a **consumer** that reads and prints those messages

Use the **root** scripts and `docker-compose.yml` as the canonical lab. Extra folders under `file1_from_class/` and `file2_from_research/` are drafts / experiments — not required.

## Architecture

```
docker compose (docker-compose.yml)
  zookeeper :2181  (admin-zookeeper-1)
       ▲
       │
     kafka :9092   (admin-kafka-1)
       ▲
       │  topic: sample-topic
       │
produce.py  ──────►  Kafka  ──────►  consume.py
  { timestamp, value }                 prints messages
```

Message schema from `produce.py`:

```json
{ "timestamp": "YYYY-MM-DD HH:MM:SS", "value": 42.35 }
```

## Prerequisites

- Docker Desktop
- Python 3.10+
- Free ports **2181** and **9092**

## Project layout

```
kafka-learn/
├── Readme.md
├── docker-compose.yml          # ← use this (Confluent Kafka + ZK)
├── produce.py                  # publisher → sample-topic
├── consume.py                  # subscriber ← sample-topic
├── script.sh                   # optional pip helper
├── file1_from_class/           # class drafts (incomplete — skip for lab)
└── file2_from_research/        # alternate compose experiments (skip for lab)
```

## Quick start

### 1. Start Kafka

```bash
cd kafka-learn
docker compose -f docker-compose.yml up -d
docker compose ps
```

Containers should be named roughly `admin-zookeeper-1` and `admin-kafka-1`.

### 2. Install the Python client

```bash
pip install kafka-python
# optional alternate package some environments need:
# pip install kafka-python-ng
```

### 3. Create the topic

```bash
docker exec admin-kafka-1 kafka-topics \
  --create \
  --topic sample-topic \
  --bootstrap-server localhost:9092 \
  --partitions 1 \
  --replication-factor 1
```

List topics to confirm:

```bash
docker exec admin-kafka-1 kafka-topics \
  --list \
  --bootstrap-server localhost:9092
```

### 4. Run producer and consumer

**Terminal A — producer**

```bash
python produce.py
```

**Terminal B — consumer**

```bash
python consume.py
```

You should see matching JSON messages in both terminals. Stop with `Ctrl+C`.

### 5. Tear down

```bash
docker compose -f docker-compose.yml down
```

## Key settings

| Item | Value |
|------|-------|
| Bootstrap servers | `localhost:9092` |
| Topic | `sample-topic` |
| Zookeeper port | `2181` |
| Producer interval | 1 second |
| Serialization | JSON → UTF-8 bytes |

## Notes & gotchas

- If `admin-kafka-1` is not the container name on your machine, run `docker ps` and substitute the actual Kafka container name.
- Do **not** run this stack together with `e2e-fraud-detection` — both use Kafka on **9092** / Zookeeper on **2181**.
- Ignore `file1_from_class/produce.py` for the lab; it has incomplete syntax and a different topic name (`transactions`).
- `KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092` is set for **host** Python clients. That is what this lab needs.

## What you should be able to explain after this lab

1. Role of Zookeeper vs the Kafka broker in this compose setup  
2. What a topic, partition, and consumer group are (at a high level)  
3. Why producers and consumers need the same bootstrap server and topic name  
4. How this pattern upgrades into the fraud-detection producer/consumer pair  
