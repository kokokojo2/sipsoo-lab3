# SOA lab 3

Microservices prototype: orchestration and choreography over REST and RabbitMQ.

## Requirements

- Docker with Compose v2
- Python 3 (standard library only, for the test scripts)

## Run

```
cp .env.example .env
docker compose up -d --build
docker compose ps
```

Wait until the services report `healthy`. The gateway listens on http://127.0.0.1:8080 and the RabbitMQ UI on http://127.0.0.1:15672 (credentials from `.env`).

Stop the stack:

```
docker compose down        # keep data
docker compose down -v     # drop the databases as well
```

## Demo users

| username | password     | plan    |
|----------|--------------|---------|
| alice    | alice-pass-1 | premium |
| bob      | bob-pass-2   | free    |
| carol    | carol-pass-3 | premium |

## Tests

Run these against a running stack:

```
python3 tests/e2e.py
python3 tests/resilience.py
docker compose exec learning python manage.py test api
```

`e2e.py` expects a fresh database, so run `docker compose down -v` and start the stack again before every run. `resilience.py` stops and starts some containers on its own.

## API specs

The specs are in `docs/`: `openapi.yaml`, `asyncapi.yaml` and `postman_collection.json`. Import the Postman collection and run `Login` first, it stores the token for the other requests.
