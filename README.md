# AgentTracer
TraceAgent


## AgentTracer SDK v0.2
Install: `pip install git+https://github.com/akkhil0024/AgentTracer.git`

Build wheel: `pip install build && python -m build`.

Local setup: Python 3.11+, Docker, Temporal CLI. Set POSTGRES_PASSWORD, run `docker compose up -d`, export DATABASE_URL=postgresql://agenttrace:<password>@localhost:5432/agenttrace. Run `temporal server start-dev`, `pip install -e .`, `python -m agenttrace.worker`, `uvicorn agenttrace.api:app --host 127.0.0.1`, and `python demo.py` in separate terminals with appropriate environment.

```python
from agenttrace import AgentTrace
sdk = await AgentTrace.connect()
trace = await sdk.start()
async with sdk.span(trace, 'supervisor', 'user-123') as root:
    async with sdk.span(trace, 'specialist', 'user-123', root):
        await your_agent.run()
await sdk.finish(trace)
```
REST: POST /traces, POST /events, POST /traces/{id}/finish, GET /traces/{id}. Updates acknowledge persistence; parent spans capture delegation. Record references, not sensitive payloads. Tests: `python -m unittest discover -s tests`.

Development only: no authentication, tenant isolation, verified identities, external hash anchoring, history rollover, outbox or framework-specific adapters. Hash chains cannot detect full rewrites or tail truncation without independent checkpoints. Do not expose publicly. Live integration tests required.

## Governance Explorer
After starting the worker and API and running `python demo.py`, open http://127.0.0.1:8000/ . Select a recent trace or enter its ID. Inspect delegation tree, recorded durations, policy decisions, approvals, event filters, evidence payload and hash-chain verification. Export JSON for offline inspection. The UI is bundled in the Python wheel. This local development UI is unauthenticated; do not expose it publicly. Hash-chain validity is not proof of authorization or evidence completeness.
