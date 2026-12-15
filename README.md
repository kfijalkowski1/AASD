# AASD 26Z

## Projekt
System agentowy polegający na aktywnym i interaktywnym treningu cyberbezpieczeństwa w fikcyjnej organizacji. Uczestnik korzysta z symulowanej poczty i czatu, reaguje na wiadomości, a po ćwiczeniu omawia swoje decyzje z tutorem. Wynik wpływa na dobór kolejnego zadania. Rozwiązanie rozwija pomysł z raportu: naukę przez doświadczenie, informację zwrotną i powtórki dopasowane do trudności uczestnika. 

## Zespół
- Marcin Jarczewski
- Krzysztof Fijałkowski
- Kajetan Rożej
- Patryk Jan Sozański

## Setup
Wymagany jest [`uv`](https://docs.astral.sh/uv/). Po sklonowaniu repozytorium uruchom:

```bash
uv run poe setup
```

Task synchronizuje zależności (`uv sync`) oraz instaluje hooki `pre-commit` (`ruff format backend`, testy architektury `pytest` oraz `ty` w trybie ostrzeżeń).

Skopiuj przykładowy plik ze zmiennymi środowiskowymi i uzupełnij wartości (m.in. klucz managed LangSmith oraz dane LLM / bazy):

```bash
cp .env.example .env
```

## Uruchomienie lokalnie (bez Dockera)

Backend korzysta domyślnie z lokalnego SQLite (`checkpoints.sqlite`), chyba że w `.env` ustawisz `DATABASE_URL`:

```bash
make dev     # uruchamia FastAPI z --reload (odpowiednik: uv run poe dev)
make demo    # uruchamia skrypt demo grafu LangGraph
make test    # uruchamia testy (pytest)
make format  # formatuje kod i sortuje importy (ruff)
```

API dostępne jest pod `http://localhost:8000` (healthcheck: `GET /health`, dokumentacja: `GET /docs`).

## Uruchomienie w kontenerach (Docker Compose)

### Profil lokalny (backend + Postgres w kontenerze)

Stawia kontener `backend` (z hot-reloadem zamontowanego `./backend`) oraz lokalnego `postgres:17-alpine` z trwałym wolumenem `postgres_data`. Nadpisuje `DATABASE_URL` na kontener Postgresa, a konfigurację LLM i managed LangSmith czyta z `.env`:

```bash
make up      # buduje i uruchamia stack w tle
make logs    # podgląd logów kontenerów
make down    # zatrzymuje i usuwa kontenery
```

Jeśli używasz lokalnego modelu LLM działającego na hoście (np. LM Studio na porcie `1234`), ustaw w `.env`:

```env
OPENAI_BASE_URL=http://host.docker.internal:1234/v1
```

### Profil managed (backend + zdalny Supabase + managed LangSmith)

Uruchamia wyłącznie kontener `backend` bez lokalnej bazy. W `.env` ustaw `APP_ENV=managed`, `DATABASE_URL` (connection string do Supabase), `SUPABASE_URL`, `SUPABASE_KEY` oraz `LANGSMITH_TRACING=true` i `LANGSMITH_API_KEY`:

```bash
make up-managed    # buduje i uruchamia backend w profilu managed
make down-managed  # zatrzymuje kontener
```