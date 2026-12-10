# Zaawansowane-programowanie
Analyze an image by counting the number of people using a YOLO model.
## Prerequisites: 
- Install requirements.txt

## How to run:
- Open two terminals
- Run ___uv run fastapi dev___ in terminal 1
- Run ___python consumer.py___ in terminal 2
- Visit `http://127.0.0.1:8000` 
- Access `/analyze_img/?url=<path-to-img>` to queue a job. You can use an absolute path from your file system.
- Copy the ID and access `/check?id=<id>` to see the result. 