import json
import time

import pika.exceptions

from common import QUEUE_NAME, declare_queue, get_connection

JOB_DURATION = 30  # sekundy
RECONNECT_DELAY = 5  # sekundy


def on_message(channel, method, properties, body):
    try:
        job = json.loads(body)
        job_id, task_name = job["id"], job["task"]
    except (ValueError, KeyError):
        print(f"[CONSUMER] Nieprawidłowa wiadomość, odrzucam: {body!r}")
        channel.basic_nack(method.delivery_tag, requeue=False)
        return

    print(f"[CONSUMER] Pobrano pracę ID: {job_id} ({task_name}). Wykonywanie ({JOB_DURATION}s)...")

    channel.connection.sleep(JOB_DURATION)
    channel.basic_ack(method.delivery_tag)

    print(f"[CONSUMER] Zakończono pracę ID: {job_id} -> STATUS: done")


def run_consumer():
    print("[CONSUMER] Konsument uruchomiony. Oczekiwanie na zadania...")
    while True:
        try:
            connection = get_connection()
            channel = connection.channel()
            declare_queue(channel)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=on_message)
            channel.start_consuming()
        except pika.exceptions.AMQPConnectionError as e:
            print(f"[CONSUMER] Utracono połączenie ({e}). Ponawiam za {RECONNECT_DELAY}s...")
            time.sleep(RECONNECT_DELAY)
        except KeyboardInterrupt:
            print("[CONSUMER] Zatrzymano.")
            break


if __name__ == "__main__":
    run_consumer()