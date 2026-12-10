import glob
import os
import uuid

from fastapi import FastAPI, HTTPException

from producer import send_to_queue

RESULTS_DIR = os.environ.get(
    "RESULTS_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"),
)

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/analyze_img")
def analyze_img(url: str = ""):
    if not url:
        raise HTTPException(status_code=400, detail="url is required")

    task_id = str(uuid.uuid4())
    try:
        send_to_queue(task_id, url)
    except Exception as e:
        print(f"Could not queue {task_id}: {e!r}")
        raise HTTPException(status_code=503, detail="Could not queue the job")

    return {"id": task_id, "status": "queued"}


@app.get("/check")
def check_img(id: str):
    try:
        id = str(uuid.UUID(id))  # validates and normalizes the id
    except ValueError:
        raise HTTPException(status_code=400, detail="id must be a valid UUID")

    # Files are named "<uuid>-<count>.<ext>"
    for path in glob.glob(os.path.join(RESULTS_DIR, f"{id}-*")):
        stem = os.path.splitext(os.path.basename(path))[0]   # "<uuid>-<count>"
        count = stem.rsplit("-", 1)[1]
        if count.isdigit():
            return {"id": id, "status": "done", "people_count": int(count)}

    return {"id": id, "status": "pending"}
