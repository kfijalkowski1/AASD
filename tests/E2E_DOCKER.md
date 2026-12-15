# E2E Docker & API Verification Playbook

Instrukcja dla agenta do pełnej weryfikacji deploymentu w Docker Compose (profil `local` z Postgres w kontenerze oraz profil `managed` ze zdalnym Supabase).

## Warunki wstępne

1. **Profil `local`**: brak dodatkowych wymagań poza działającym daemonem Dockera. Start przez `make up`, sprzątanie przez `make down`.
2. **Profil `managed`**: w `.env` musi być ustawione `APP_ENV=managed` oraz `DATABASE_URL` wskazujący na zdalną bazę Supabase. Start przez `make up-managed`, sprzątanie przez `make down-managed`.

## Scenariusz testowy (8 kroków)

1. **Healthcheck**: `GET http://localhost:8000/health` → `200 OK`, body `{"status": "OK"}`.
2. **Nieistniejąca sesja**: `GET http://localhost:8000/sessions/does-not-exist` → `404 Not Found`.
3. **Start sesji**: `POST http://localhost:8000/sessions` z body `{"user_id": "e2e-user"}` → `201 Created`, zwraca `execution_id`.
4. **Pierwszy `interrupt()`**: polluj `GET /sessions/{execution_id}` aż `interrupt != null` i `next_nodes == ["user_react"]` (status `"running"`). Zapamiętaj pełny snapshot.
5. **Trwałość po restarcie kontenera**:
   - dla `local`: `docker compose -f docker-compose.yml -f docker-compose.local.yml restart backend`
   - dla `managed`: `docker compose -f docker-compose.yml restart backend`
   Poczekaj aż `GET /health` ponownie zwróci `200 OK`.
6. **Porównanie stanu po restarcie**: `GET /sessions/{execution_id}` → odpowiedź musi być **identyczna** ze snapshotem sprzed restartu (dowód trwałego zapisu checkpointu w Postgresie / Supabase).
7. **Pełny przebieg sesji do `completed`**: w pętli odczytuj `next_nodes[0]` i wysyłaj `POST /sessions/{execution_id}/react` (oczekiwane `202 Accepted` + `{"status": "accepted"}`):
   - `user_react` → `{"payload": {"flagged": true, "opened": true, "clicked": false}}`
   - `user_debrief` → `{"payload": {"ack": true}}`
   - `user_quiz` → `{"payload": "A, B, C"}`
   Kontynuuj aż `status == "completed"` (oczekiwane kroki od `planner` przez `guard:reject`/`guard:accept` po `tutor:update`).
8. **Konflikt po zakończeniu**: ponowne `POST /sessions/{execution_id}/react` z dowolnym payloadem → `409 Conflict`.

## Gotowa komenda weryfikacyjna

Ustaw `PROFILE=local` (dla `make up`) albo `PROFILE=managed` (dla `make up-managed`) i uruchom przez `uv run`:

```bash
PROFILE=local uv run python - <<'EOF'
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

BASE = "http://localhost:8000"
PROFILE = os.environ.get("PROFILE", "local")
COMPOSE_CMD = (
    ["docker", "compose", "-f", "docker-compose.yml", "-f", "docker-compose.local.yml"]
    if PROFILE == "local"
    else ["docker", "compose", "-f", "docker-compose.yml"]
)


def req(method: str, path: str, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    r = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def wait_healthy(timeout=20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            c, d = req("GET", "/health")
            if c == 200 and d == {"status": "OK"}:
                return c, d
        except Exception:
            pass
        time.sleep(0.5)
    raise TimeoutError("Backend did not become healthy in time")


def wait_for_interrupt_or_done(execution_id: str, timeout=15.0):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        code, data = req("GET", f"/sessions/{execution_id}")
        last = (code, data)
        if code == 200:
            if data["status"] in ("completed", "aborted"):
                return code, data
            if data["interrupt"] is not None:
                return code, data
        time.sleep(0.3)
    raise TimeoutError(f"Timed out waiting for session state: {last}")


# 1. Health
code, data = wait_healthy()
assert code == 200 and data == {"status": "OK"}

# 2. 404 on unknown session
code, _ = req("GET", "/sessions/does-not-exist")
assert code == 404

# 3. Start session
code, data = req("POST", "/sessions", {"user_id": f"{PROFILE}-e2e-user"})
assert code == 201
exec_id = data["execution_id"]

# 4. Wait for first interrupt
_, before_restart = wait_for_interrupt_or_done(exec_id)
assert before_restart["interrupt"] is not None

# 5. Restart backend container
subprocess.run([*COMPOSE_CMD, "restart", "backend"], check=True, capture_output=True)
wait_healthy()

# 6. Verify state survived restart
code, after_restart = req("GET", f"/sessions/{exec_id}")
assert code == 200 and after_restart == before_restart

# 7. Drive full flow to completion
while True:
    _, state = wait_for_interrupt_or_done(exec_id)
    if state["status"] in ("completed", "aborted"):
        assert state["status"] == "completed", f"Unexpected final status: {state}"
        break
    node = state["next_nodes"][0]
    payloads = {
        "user_react": {"flagged": True, "opened": True, "clicked": False},
        "user_debrief": {"ack": True},
        "user_quiz": "A, B, C",
    }
    code, _ = req("POST", f"/sessions/{exec_id}/react", {"payload": payloads[node]})
    assert code == 202
    time.sleep(0.4)

# 8. Verify 409 Conflict after completion
code, _ = req("POST", f"/sessions/{exec_id}/react", {"payload": "extra"})
assert code == 409

print(f"ALL E2E CHECKS PASSED ({PROFILE})!")
EOF
```
