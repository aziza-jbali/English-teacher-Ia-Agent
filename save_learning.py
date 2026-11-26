from memory import init_db, save_learning_event, get_learning_history

init_db()

event_id = save_learning_event(
    event_type="topic_changed",
    topic="PID Control",
    subtopic="Siemens TIA Portal",
    context="Testing historical learning timeline."
)

print("Saved event ID:", event_id)

history = get_learning_history(limit=10)

for event in history:
    print(event)