def apply_feedback(schedule_obj, feedback):
    schedule = schedule_obj["schedule"]
    remaining = schedule_obj["remaining"]

    new_schedule = []

    for entry in schedule:
        t = entry["task_id"]
        action = feedback.get(t)

        if action == "remove":
            continue
        elif action == "reschedule":
            remaining.append(entry)
        else:
            new_schedule.append(entry)

    return {"schedule": new_schedule, "remaining": remaining}
