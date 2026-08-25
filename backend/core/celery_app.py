from celery import Celery

from core.config import settings

celery_app = Celery(
    "blog_generator",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)
celery_app.conf.task_default_queue = "blog_generator"
