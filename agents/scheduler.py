import datetime

def generate_schedule(tasks, start_time="09:00", day_minutes=480):
    """
    Simple greedy scheduler:
    - sorts by priority (high, medium, low)
    - assigns time slots sequentially starting from start_time
    - returns dict with 'schedule' list and 'remaining' list
    """
    def pri(p):
        return {"high":0, "medium":1, "low":2}.get(p, 1)

    # parse start_time
    try:
        h, m = map(int, start_time.split(":"))
    except Exception:
        h, m = 9, 0

    today = datetime.date.today()
    cursor = datetime.datetime(today.year, today.month, today.day, h, m)
    end_of_day = cursor + datetime.timedelta(minutes=day_minutes)

    # sort tasks by priority then original order
    tasks_sorted = sorted(tasks, key=lambda t: pri(t.get("priority", "medium")))

    schedule = []
    remaining = []

    for t in tasks_sorted:
        duration = int(t.get("est_minutes", 30))
        end_time = cursor + datetime.timedelta(minutes=duration)
        if end_time <= end_of_day:
            schedule.append({
                "task_id": t.get("id"),
                "title": t.get("title"),
                "start": cursor.isoformat(),
                "end": end_time.isoformat(),
                "duration_min": duration,
                "priority": t.get("priority"),
                "deadline": t.get("deadline")
            })
            cursor = end_time
        else:
            remaining.append(t)

    return {"schedule": schedule, "remaining": remaining}
