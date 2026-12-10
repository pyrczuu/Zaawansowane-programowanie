import json
import pika
from pika import exceptions
from config import get_params

QUEUE_NAME = "img_queue"


def send_to_queue(task_id: str, url: str) -> None:
    connection = pika.BlockingConnection(get_params())
    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True,
            arguments={"x-queue-type": "quorum"},
        )
        channel.confirm_delivery()

        task = {"task_id": task_id, "url": url}

        try:
            channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=json.dumps(task).encode("utf-8"),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json",
                    message_id=task_id,
                ),
                mandatory=True,
            )
            print(f"Published and confirmed: {task_id}")
        except (pika.exceptions.UnroutableError, pika.exceptions.NackError) as e:
            raise RuntimeError(f"Failed to enqueue task {task_id}") from e
    finally:
        connection.close()
