import json
import os
import traceback
from urllib.parse import urlparse

import pika

from analyze_img import count_people
from config import get_params

QUEUE_NAME = "img_queue"

RESULTS_DIR = os.environ.get(
    "RESULTS_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"),
)


def get_extension(url: str) -> str:
    ext = os.path.splitext(urlparse(url).path)[1].lstrip(".")
    return ext or "jpg"


def handle_message(ch, method, properties, body):
    try:
        task = json.loads(body)
        task_id = task["task_id"]
        print(f"Processing task: {task_id}")

        num_people, result = count_people(url=task["url"])

        os.makedirs(RESULTS_DIR, exist_ok=True)
        filepath = os.path.join(
            RESULTS_DIR, f"{task_id}-{num_people}.{get_extension(task['url'])}"
        )
        result.save(filename=filepath)
        print(f"Saved {filepath}")
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except json.JSONDecodeError:
        print(f"Received an invalid JSON: {body}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        print(f"Received an error: {e!r}")
        traceback.print_exc()
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def main():
    print(f"Results dir: {RESULTS_DIR}")
    connection = pika.BlockingConnection(get_params())
    channel = connection.channel()
    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True,
        arguments={"x-queue-type": "quorum"},
    )
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=handle_message)

    print("Waiting for messages. To exit press CTRL+C")
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("Closing connection")
        channel.stop_consuming()
    finally:
        connection.close()


if __name__ == "__main__":
    main()
