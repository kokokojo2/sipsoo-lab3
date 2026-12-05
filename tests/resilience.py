import time

from common import answers_for, call, check, compose, login, wait_for

token, user_id = login("carol", "carol-pass-3")
_, baseline = call("GET", f"/statistics/stats/{user_id}", token=token)
print("baseline", baseline)

print("== stop the statistics consumer")
compose("stop", "statistics_worker")

status, session = call("POST", "/learning/sessions/start", {"topic_id": 2, "count": 3}, token)
check("session started while consumer is down", status == 201)
status, result = call("POST", f"/learning/sessions/{session['session_id']}/complete",
                      {"answers": answers_for(session, 2)}, token)
check("learning completes the session without the consumer", status == 200, str(result))

time.sleep(3)
_, stale = call("GET", f"/statistics/stats/{user_id}", token=token)
check("statistics unchanged while consumer is down", stale["total_answers"] == baseline["total_answers"], str(stale))

queue = compose("exec", "-T", "rabbitmq", "rabbitmqctl", "list_queues", "name", "messages_ready")
print(queue.strip())
check("event is waiting in the queue", any(
    line.startswith("statistics.session_completed") and line.split()[-1] == "1"
    for line in queue.splitlines()
))

print("== start the consumer again")
compose("start", "statistics_worker")

def caught_up():
    _, stats = call("GET", f"/statistics/stats/{user_id}", token=token)
    return stats if stats["total_answers"] == baseline["total_answers"] + 3 else None

stats = wait_for(caught_up, timeout=40)
check("queued event is processed after restart", stats is not None, str(stats))

print("== stop question bank: learning degrades with 503")
compose("stop", "question_bank")
status, body = call("POST", "/learning/sessions/start", {"topic_id": 2}, token)
check("learning reports upstream failure", status == 503, str(body))
compose("start", "question_bank")
recovered = wait_for(lambda: call("POST", "/learning/sessions/start", {"topic_id": 2}, token)[0] == 201, timeout=60, interval=3)
check("learning recovers after question bank returns", bool(recovered))
print("RESILIENCE OK")
