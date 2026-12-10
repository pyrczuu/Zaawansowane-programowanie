from fastapi import HTTPException
from ultralytics import YOLO


model = YOLO("model/yolo11n.pt")

def count_people(url: str = ""):
    if not url:
        raise ValueError("url is required")

    results = model.predict(source=url, classes=[0], verbose=False)
    result = results[0]
    return len(result.boxes), result