# InjectionLab

A sandboxed testbed for measuring prompt-injection attacks on tool-using AI agents, and comparing defences on how much they block and how much they break.

> Status: week 1 — building the fake environment.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -v
```

## Layout

```
injectionlab/env/   fake world: inbox, outbox, files, calendar, web pages
fixtures/           starting states for tasks (JSON)
tests/              pytest specs
```
