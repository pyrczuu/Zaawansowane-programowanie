import json
import sys
import uuid

import pika

from common import QUEUE_NAME, declare_queue, get_connection


def add_jobs(count=1, task_description="Rozmowa telefoniczna"):
    connection = get_connection()
    try:
        channel = connection.channel()
        declare_queue(channel)
        channel.confirm_delivery()  # potwierdzenie, że broker przyjął wiadomość

        for i in range(count):
            job_id = str(uuid.uuid4())[:8]
            desc = f"{task_description} #{i + 1}" if count > 1 else task_description
            body = json.dumps({"id": job_id, "task": desc})

            channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=body,
                properties=pika.BasicProperties(
                    delivery_mode=pika.DeliveryMode.Persistent,  # zapis na dysk
                    content_type="application/json",
                ),
                mandatory=True,
            )
        print(f"[PRODUCER] Dodano {count} zadań do kolejki RabbitMQ.")
    finally:
        connection.close()


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    add_jobs(count)