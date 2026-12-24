from temporalio.client import Client
from temporalio.common import WorkflowIDReusePolicy
from .schema import Event
from uuid import uuid4
from contextlib import asynccontextmanager
from time import perf_counter

class AgentTrace:
    def __init__(self, client): self.client = client

    @classmethod
    async def connect(cls, address="localhost:7233", namespace="default"):
        return cls(await Client.connect(address, namespace=namespace))

    async def start(self, trace_id=None):
        trace_id = trace_id or str(uuid4())
        await self.client.start_workflow("ProvenanceWorkflow", trace_id, id="agenttrace:"+trace_id, task_queue="agenttrace", id_reuse_policy=WorkflowIDReusePolicy.REJECT_DUPLICATE)
        return trace_id

    async def record(self, event: Event):
        return await self.client.get_workflow_handle("agenttrace:"+event.trace_id).execute_update("record", event.model_dump(mode="json"), id=event.event_id)

    async def finish(self, trace_id):
        h = self.client.get_workflow_handle("agenttrace:"+trace_id)
        await h.execute_update("finish")
        await h.result()

    @asynccontextmanager
    async def span(self, trace_id, agent_id, actor_id, parent_span_id=None):
        span_id = str(uuid4())
        base = dict(trace_id=trace_id, span_id=span_id, agent_id=agent_id, actor_id=actor_id, parent_span_id=parent_span_id)
        await self.record(Event(**base, kind="agent.start"))
        start = perf_counter()
        try:
            yield span_id
        except BaseException:
            await self.record(Event(**base, kind="agent.error", duration_ms=(perf_counter()-start)*1000))
            raise
        else:
            await self.record(Event(**base, kind="agent.end", duration_ms=(perf_counter()-start)*1000))
