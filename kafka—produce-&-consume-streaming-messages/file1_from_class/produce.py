from kafka import KafkaProducer
import json
import time
import random

from datetime import datetime

def create_producer():
    return KafkaProducer(
        bootstrap_servers=["localhost:9092"],
        value_serializer=lambda m: json.dumps(m).encode("utf-8")
    )

def generate_message():
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "amount": round(random.uniform(a:500, b:2000), 2)
    }

def main():
    producer = create_producer()

    try:
        while True:
            message = generate_message()
            producer.send(topic:"transactions", message)
            print(f"Sent message: {message}")
            time.sleep(1)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        producer.close()

if __name__ == "__main__":
    main()