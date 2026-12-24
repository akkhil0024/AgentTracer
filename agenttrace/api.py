import os, json, asyncpg
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .store import verify
from .sdk import AgentTrace
from .schema import Event

@asynccontextmanager
async def lifespan(app):
    app.state.pool = await asyncpg.create_pool(os.environ["DATABASE_URL"])
    try:
        app.state.sdk = await AgentTrace.connect(os.getenv("TEMPORAL_ADDRESS","localhost:7233"))
        yield
    finally:
        await app.state.pool.close()

app = FastAPI(lifespan=lifespan)

@app.post("/traces")
async def start():
    return {"trace_id":await app.state.sdk.start()}

@app.post("/events")
async def record(event: Event):
    return await app.state.sdk.record(event)

@app.post("/traces/{trace_id}/finish")
async def finish(trace_id: str):
    await app.state.sdk.finish(trace_id)
    return {"closed":True}

@app.get("/traces/{trace_id}")
async def lineage(trace_id: str):
    rows = await app.state.pool.fetch("SELECT seq,payload::text,previous_hash,digest,recorded_at FROM provenance WHERE trace_id=$1 ORDER BY seq",trace_id)
    if not rows: raise HTTPException(404,"No events")
    events = [dict(seq=r["seq"],event=json.loads(r["payload"]),previous_hash=r["previous_hash"],digest=r["digest"],recorded_at=r["recorded_at"]) for r in rows]
    edges = [{"parent":r["event"]["parent_span_id"],"child":r["event"]["span_id"]} for r in events if r["event"]["kind"]=="agent.start" and r["event"]["parent_span_id"]]
    return {"trace_id":trace_id,"hash_chain_valid":verify(events),"events":events,"edges":edges}
