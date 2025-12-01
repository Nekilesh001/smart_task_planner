import re

def parse_tasks(text):
    """
    Parse tasks from plain text (one task per line).
    Returns a list of dictionaries: id, raw, title, est_minutes, priority, deadline.
    """
    tasks = []
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for i, line in enumerate(lines):

        priority = "medium"
        if re.search(r'\b(urgent|asap|now|today)\b', line, re.I):
            priority = "high"
        if re.search(r'\b(optional|whenever|sometime)\b', line, re.I):
            priority = "low"

        est = 30
        if re.search(r'\b(meeting|call)\b', line, re.I):
            est = 60
        if re.search(r'\b(report|slides|presentation|write|draft)\b', line, re.I):
            est = 90
        if re.search(r'\b(email|reply|respond)\b', line, re.I):
            est = 15

        deadline = None
        match = re.search(r'(\d{4}-\d{2}-\d{2})', line)
        if match:
            deadline = match.group(1)

        tasks.append({
            "id": f"T{i+1}",
            "raw": line,
            "title": line,
            "priority": priority,
            "est_minutes": est,
            "deadline": deadline
        })

    return tasks
