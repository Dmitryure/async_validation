from fastapi import FastAPI
from pydantic import BaseModel
from celery_app.worker import process_text_task
import hashlib

from db.db_manager import db_manager

app = FastAPI()


class TextRequest(BaseModel):
    text: str


@app.post("/text")
async def process_text(request: TextRequest):
    text = request.text
    text_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()

    # Check if result already exists
    existing_result = db_manager.get_by_hash(text_hash)
    if existing_result:
        return existing_result

    # Send task to Celery if not found
    task = process_text_task.delay(text_hash, {"hash": text_hash, "text": text})

    return {"received_text": text, "length": len(text), "task_id": task.id, "hash": text_hash}


@app.get("/results")
async def get_results():
    try:
        results = db_manager.get_recent_results()
        return {"results": results}
    except Exception as e:
        return {"error": str(e)}


@app.get("/")
async def root():
    return {"message": "FastAPI server is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
