from kafka import KafkaConsumer
import json


def create_consumer():
    return KafkaConsumer(
        'sample-topic',
        bootstrap_servers=['localhost:9092'],
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    )


def main():
    consumer = create_consumer()
    try:
        for message in consumer:
            transaction_data = message.value
            print(f"Received transaction: {transaction_data['transaction_id']} | amount {transaction_data['amount']}")

    except Exception as e:
        print(f"Error: {e}")

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
