from watchfiles import run_process
import os

if __name__ == "__main__":
    run_process(
        "celery_app", 
        target="celery -A celery_app.worker worker --loglevel=info", 
        target_type="command",
    )
