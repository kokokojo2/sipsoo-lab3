import time

from common import answers_for, call, call_traced, check, compose, login, wait_for

print("== login through gateway")
token, user_id = login("alice", "alice-pass-1")
alice_id = user_id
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
print("== fan-out: registration reaches billing and statistics")
username = f"user{int(time.time())}"
status, created = call("POST", "/identity/register", {"username": username, "password": "secret-pass"})
check("user registered", status == 201, str(created))
status, _ = call("POST", "/identity/register", {"username": username, "password": "secret-pass"})
check("duplicate username is rejected", status == 409)
new_token, new_id = login(username, "secret-pass")

def free_plan():
    code, body = call("GET", f"/billing/subscriptions/{new_id}", token=new_token)
    return body if code == 200 else None

plan = wait_for(free_plan, timeout=20)
check("billing created a free subscription from the event", plan is not None and plan["plan"] == "free", str(plan))

def empty_stats():
    code, body = call("GET", f"/statistics/stats/{new_id}", token=new_token)
    return body if code == 200 else None

check("statistics created empty counters from the event", wait_for(empty_stats, timeout=20) is not None)

print("== state transfer: upgrade propagates to learning")
status, _ = call("POST", "/learning/sessions/start", {"topic_id": 1}, new_token)
check("free user is denied", status == 403)
status, upgraded = call("POST", f"/billing/subscriptions/{new_id}/upgrade", token=new_token)
check("upgrade accepted", status == 200 and upgraded["premium_access"], str(upgraded))
status, _ = call("POST", f"/billing/subscriptions/{alice_id}/upgrade", token=new_token)
check("cannot upgrade another user", status == 403)

started = wait_for(lambda: call("POST", "/learning/sessions/start", {"topic_id": 1}, new_token)[0] == 201, timeout=20)
check("learning sees the new plan from the event", bool(started))

print("== degradation: ai limit falls back to static explanations")
status, quiz = call("POST", "/learning/sessions/start", {"topic_id": 2, "count": 4}, token)
check("session started", status == 201)
status, _ = call("GET", f"/learning/sessions/{quiz['session_id']}/explanations", token=token)
check("explanations are unavailable before completion", status == 409)
wrong = [{"question_id": q["id"], "is_correct": False} for q in quiz["questions"]]
call("POST", f"/learning/sessions/{quiz['session_id']}/complete", {"answers": wrong}, token)
status, explained = call("GET", f"/learning/sessions/{quiz['session_id']}/explanations", token=token)
sources = [item["source"] for item in explained["explanations"]]
check("explanations returned", status == 200 and len(sources) == 4, str(sources))
check("limit exhausted: some texts come from the static bank", explained["degraded"] and "static" in sources and "ai" in sources, str(sources))
check("every explanation has text", all(item["text"] for item in explained["explanations"]))

print("== api composition: dashboard")
status, dashboard = call("GET", "/learning/dashboard", token=token)
check("dashboard aggregates all sources", status == 200 and dashboard["unavailable"] == []
      and dashboard["statistics"] and dashboard["subscription"] and dashboard["topics"], str(dashboard["unavailable"]))
check("dashboard lists recent sessions", len(dashboard["recent_sessions"]) >= 2)
print("== tracing: one request id across services and events")
trace = f"trace-{int(time.time())}"
status, body, headers = call_traced("GET", "/question-bank/topics", token=token, request_id=trace)
check("request id is echoed back", status == 200 and headers["X-Request-ID"] == trace)
status, body, headers = call_traced("GET", "/question-bank/topics", token=token)
check("gateway generates an id when none is sent", status == 200 and len(headers["X-Request-ID"]) >= 16, headers["X-Request-ID"])

status, session_body, _ = call_traced("POST", "/learning/sessions/start", {"topic_id": 3, "count": 2}, token, request_id=trace)
check("traced session started", status == 201)

def seen_in(services, marker):
    return all(
        any(marker in line for line in compose("logs", "--no-color", service).splitlines())
        for service in services
    )

check("id is logged by gateway, learning and question bank", bool(wait_for(lambda: seen_in(["gateway", "learning", "question_bank"], trace), timeout=15)))

chain = f"chain-{int(time.time())}"
status, _, _ = call_traced("POST", "/identity/register", {"username": f"trace{int(time.time())}", "password": "secret-pass"}, request_id=chain)
check("traced registration", status == 201)
workers = ("identity", "billing_worker", "statistics_worker", "learning_worker")
check("id follows the event to billing, statistics and learning workers", bool(wait_for(lambda: seen_in(workers, chain), timeout=25)))
print("E2E OK")
