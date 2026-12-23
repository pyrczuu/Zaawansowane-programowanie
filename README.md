# Zaawansowane-programowanie
The following instructions are for Linux / macOS users.

### How to run:
- Navigate to project directory
- Create virtual environment with `python3 -m venv .venv`
- Activate venv with `source .venv bin/activate`
- Install required packages with `pip install -r requirements.txt`
- Run the app with `uv run fastapi dev`

### Tests:
- To run integration test use `pytest -v`