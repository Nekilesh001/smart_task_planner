import json
import os

MEM_FILE = os.path.join(os.path.dirname(__file__), "..", "memory.json")

def load_memory():
    if os.path.exists(MEM_FILE):
        with open(MEM_FILE, "r") as f:
            return json.load(f)
    return {"prefs": {"start_time": "09:00", "workday_minutes": 480}, "history": []}

def save_memory(data):
    with open(MEM_FILE, "w") as f:
        json.dump(data, f, indent=2)

def update_preferences(prefs):
    mem = load_memory()
    mem["prefs"].update(prefs)
    save_memory(mem)

def add_history(entry):
    mem = load_memory()
    mem["history"].append(entry)
    save_memory(mem)
