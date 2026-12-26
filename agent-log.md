# Agent log

- **Assistant used:** OpenCode coding agent in this workspace (model: opencode/big-pickle) to inspect the repo, refactor code, and run checks.
- **What I reviewed/changed:** server tool definitions, auth/rate-limit handling, notice search/output shaping, tests, and assignment docs.
- **Card note:** roll 1552 was not present in the published `scenarios.yaml` (it ended at 1532). I kept the local provisional roll-1552 card already present in this workspace and marked it as provisional in docs.
- **Verification run locally:** `python -m scenario 1552` and `python -m pytest -q` (19 passed, 1 skipped).
- **Not verified here:** MCP SDK was not installed in this environment and package installation could not reach PyPI (`Temporary failure in name resolution`), so `clients/nightly.py` and the MCP integration test path that depends on the SDK were not executed locally. GitHub CI installs `requirements.txt` and runs those checks.
- **Change request:** the README mentions a 13 December change request, but the text was not in this repo snapshot. No behavior was invented for it; legacy `search_notices(query, max_results)` behavior and `doc_id` were preserved.
