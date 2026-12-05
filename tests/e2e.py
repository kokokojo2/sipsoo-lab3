from common import answers_for, call, check, login, wait_for

print("== login through gateway")
token, user_id = login("alice", "alice-pass-1")
check("login returns a token", bool(token), f"user_id={user_id}")

status, _ = call("POST", "/identity/login", {"username": "alice", "password": "wrong"})
check("wrong password is rejected", status == 401)

status, _ = call("GET", "/question-bank/topics")
check("question bank rejects requests without a token", status == 401)

print("== orchestration: start session")
status, before = call("GET", f"/statistics/stats/{user_id}", token=token)
check("statistics reachable", status == 200, str(before))

status, session = call("POST", "/learning/sessions/start", {"topic_id": 1, "count": 4}, token)
check("session started", status == 201, f"session_id={session.get('session_id')}")
check("session contains 4 questions", len(session["questions"]) == 4)
check("every question has answers", all(len(q["answers"]) == 4 for q in session["questions"]))
check("all questions are new on first run", all(q["category"] == "new" for q in session["questions"]))

print("== free plan is denied by billing")
free_token, _ = login("bob", "bob-pass-2")
status, body = call("POST", "/learning/sessions/start", {"topic_id": 1}, free_token)
check("free user cannot start a session", status == 403, str(body))

print("== choreography: complete session")
status, result = call("POST", f"/learning/sessions/{session['session_id']}/complete",
                      {"answers": answers_for(session, 3)}, token)
check("session completed", status == 200 and result["correct"] == 3, str(result))

status, _ = call("POST", f"/learning/sessions/{session['session_id']}/complete",
                 {"answers": answers_for(session, 3)}, token)
check("completing twice is rejected", status == 409)

def stats_updated():
    _, stats = call("GET", f"/statistics/stats/{user_id}", token=token)
    return stats if stats["total_answers"] == before["total_answers"] + 4 else None

stats = wait_for(stats_updated, timeout=20)
check("statistics updated asynchronously", stats is not None, str(stats))
check("correct and incorrect counters", stats["correct_answers"] - before["correct_answers"] == 3
      and stats["incorrect_answers"] - before["incorrect_answers"] == 1)

print("== adaptive selection reflects history")
status, second = call("POST", "/learning/sessions/start", {"topic_id": 1, "count": 4}, token)
categories = {q["id"]: q["category"] for q in second["questions"]}
check("history changes categories", "weak" in categories.values() or "learning" in categories.values(), str(categories))

print("== ai assistant through gateway")
status, explanation = call("POST", "/ai/explanations", {"question_id": 1}, token)
check("explanation returned", status == 200 and explanation["explanation"], explanation["explanation"])
print("E2E OK")
