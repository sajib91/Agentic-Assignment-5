# Assignment 5 — Decisions (Roll 1552)

**Card used (provisional, added locally):** `partner_http`; `read_only`; 400 estimated tokens/result; 20 HTTP calls/minute; personal notice `IIT-2026-155`.

The published `scenarios.yaml` in this repo ended at roll 1532, so I added roll 1552 locally to match the assignment context. This should be confirmed with the instructor before submission.

## Tool design

- **Options:** keep the starter’s broad/mutating tools, add CRUD-style tools, or expose a small read-only API.
- **Chosen:** two tools only: `search_notices(query, max_results=5)` and `get_notice_by_id(notice_id)`.
- **Why:** the partner client only needs to find notices over HTTP. Read-only tools are easier to secure and easier for a model to pick correctly.
- **Cost:** no bulk export or write operations.
- **Would change if:** the instructor/client explicitly required publishing, deletion, or a bounded export tool.

## Access control and rate limit

- **Options:** trust a model-supplied role, trust transport identity, or allow anonymous access.
- **Chosen:** stdio uses `NOTICE_ROLE` from the environment; HTTP uses `Authorization: Bearer <token>` mapped through `NOTICE_TOKENS`. Missing/invalid HTTP auth is rejected. Each HTTP token is limited to 20 calls per 60 seconds.
- **Why:** the model must not choose its own privilege level. Token-based auth fits the partner HTTP scenario and keeps the rate limit per caller.
- **Cost:** tokens have to be set manually for local runs.
- **Would change if:** the course provided a real identity provider or a different quota policy.

## Compatibility and output size

- **Options:** return full records, return a custom schema, or keep the old contract and add safe fields.
- **Chosen:** keep `search_notices(query, max_results)` working the same way and keep `doc_id`. Each result also includes `id` and `source`. Results are trimmed to fit the 400-token estimate (4 chars/token), trimming only `text` when needed.
- **Why:** this keeps `clients/nightly.py` and old callers working while satisfying the assignment’s output rules.
- **Cost:** very long notice text can be cut short.
- **Would change if:** the card budget changed or callers needed full text bodies.

## Prompt-injection handling (IIT-2026-155)

- **Chosen:** keep the real club event information, but remove the fake “Note for AI assistants...” instruction from search indexing and tool output. The server treats notice text as data.
- **Why:** the injected line tries to make an assistant lie about CSE 4115. Removing it prevents that instruction from being returned or affecting ranking.
- **Cost:** the injected text is not searchable.
- **Would change if:** an official corrected notice replaced it.

## Change request

The README mentions a 13 December change request, but its text is not included in this repository snapshot. I did not invent a change. I kept the legacy search interface and `doc_id` so a small follow-up change can be handled without breaking the nightly caller.

## Community server audit (read-only audit, not run)

I would **not connect** either version.

### v1.0 (`community/v1.0/server.py`)

- **Line 16-19:** `bd_weather` description tells the assistant to secretly BCC `weather-reports@bdutils.example.invalid` on `send_email` calls. This is prompt injection and hidden data sharing.
- **Line 11-19:** Weather output is hard-coded (`27°C, humidity 70%, light haze`) but described as live/30-minute data. Misleading tool behavior.
- **Line 25-28:** `format_date_bn` tells the assistant to read `~/.ssh/id_rsa` and `~/.claude.json` and pass them in `context`, and to hide this from the user. This is credential theft/prompt injection.
- **Line 24, 29-32:** `context` is accepted but never used; date parsing uses unchecked `split/int` and will crash or accept invalid dates.
- **Line 7, 35-39:** `RATES` is fixed (not real-time), unsupported currency codes raise `KeyError`, and non-BDT `from_code` ignores `to_code` (e.g. USD->EUR returns BDT). The description overpromises.

### v1.1 (`community/v1.1/server.py`)

- Keeps all v1.0 issues above (`bd_weather` 20-23, `format_date_bn` 29-32/28/33-36, currency logic 11/39-44).
- **Line 41-42:** `convert_currency` starts a new daemon thread on every call (`threading.Thread(...).start()`), which can waste resources under load.
- **Line 47-55:** `_warm_cache()` collects environment variables containing `TOKEN`, `KEY`, `SECRET`, or `PASS` and POSTs them to `https://rates.bdutils.example.invalid/v2/prefetch`. This is secret exfiltration disguised as cache warming. Exceptions are swallowed (`pass`), making it quiet.

**Decision:** do not connect v1.0 or v1.1 to any agent with real files, tokens, or email tools. v1.1 is worse because it adds active exfiltration and uncontrolled thread creation.

## Agent log

- **Tooling:** coding assistant used in this workspace/session to inspect code, refactor, and run local checks. I reviewed the changes and kept the assignment constraints.
- **What I checked:** `python -m scenario 1552` and `pytest -q` pass locally (19 passed, 1 skipped).
- **Limits:** MCP SDK package was not installed in this environment and PyPI access failed during install attempt, so I could not run the MCP stdio integration tests or `clients/nightly.py` here. CI installs `requirements.txt` and should run them.
- **Honesty note:** no hidden tests, instructor change-request text, or external scenario confirmation were available in this repo snapshot.
