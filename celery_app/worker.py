from celery import Celery
import os

from db.db_manager import db_manager


celery_app = Celery(
    "text_processor",
    broker=os.getenv("CELERY_BROKER_URL",
                     "amqp://guest:guest@rabbitmq:5672//"),
    backend="rpc://"
)

celery_app.conf.update(
    task_default_queue='celery_new',
    task_queues={
        'celery_new': {
            'exchange': 'celery_new',
            'routing_key': 'celery_new',
        }
    },
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    worker_disable_rate_limits=True,
    worker_send_task_events=False,
    task_send_sent_event=False,
    task_ignore_result=False
)


@celery_app.task(bind=True, queue='celery_new')
def process_text_task(self, hash: str, result):
    db_manager.save_text_result(hash, result)
    return f"Processed: {hash}"
