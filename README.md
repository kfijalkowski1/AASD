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

**Uruchomienie serwera**
```bash
uv run poe dev
```