from celery import Celery

from app.config import settings

app = Celery("tasks", broker=settings.REDIS_URL + "/0", include=["app.tasks.tasks"])

if __name__ == "__main__":
    app.start()
