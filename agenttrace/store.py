import hashlib, json
from temporalio import activity
from temporalio.exceptions import ApplicationError

DDL = """CREATE TABLE IF NOT EXISTS provenance (
 trace_id text NOT NULL, seq bigint NOT NULL, event_id text NOT NULL,
 payload jsonb NOT NULL, previous_hash text NOT NULL, digest text NOT NULL,
 recorded_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(trace_id,seq), UNIQUE(trace_id,event_id));"""

def digest(previous, event):
    return hashlib.sha256((previous+"\n"+json.dumps(event,sort_keys=True,separators=(",",":"),allow_nan=False)).encode()).hexdigest()

def verify(rows):
    previous = "GENESIS"
    for i,r in enumerate(rows,1):
        if r["seq"] != i or r["previous_hash"] != previous or r["digest"] != digest(previous,r["event"]):
            return False
        previous = r["digest"]
    return bool(rows)

class Store:
    def __init__(self,pool): self.pool = pool

    @activity.defn(name="persist_event")
    async def persist(self,event:dict):
        trace = event["trace_id"]
        async with self.pool.acquire() as c, c.transaction():
            await c.execute("SELECT pg_advisory_xact_lock(hashtextextended($1,0))",trace)
            old = await c.fetchrow("SELECT seq,digest,payload::text FROM provenance WHERE trace_id=$1 AND event_id=$2",trace,event["event_id"])
            if old:
                if json.loads(old["payload"]) != event:
                    raise ApplicationError("Conflicting event ID",non_retryable=True)
                return {"seq":old["seq"],"digest":old["digest"]}
            last = await c.fetchrow("SELECT seq,digest FROM provenance WHERE trace_id=$1 ORDER BY seq DESC LIMIT 1",trace)
            seq = last["seq"]+1 if last else 1
            prev = last["digest"] if last else "GENESIS"
            h = digest(prev,event)
            await c.execute("INSERT INTO provenance(trace_id,seq,event_id,payload,previous_hash,digest) VALUES($1,$2,$3,$4::jsonb,$5,$6)",trace,seq,event["event_id"],json.dumps(event),prev,h)
            return {"seq":seq,"digest":h}
