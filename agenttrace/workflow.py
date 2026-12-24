import asyncio
from datetime import timedelta
from temporalio import workflow
from temporalio.exceptions import ApplicationError

@workflow.defn
class ProvenanceWorkflow:
    def __init__(self):
        self.closed = False
        self.lock = asyncio.Lock()

    @workflow.run
    async def run(self, trace_id: str):
        self.trace_id = trace_id
        await workflow.wait_condition(lambda: self.closed and workflow.all_handlers_finished())

    @workflow.update
    async def record(self, event: dict) -> dict:
        async with self.lock:
            if self.closed or event["trace_id"] != self.trace_id:
                raise ApplicationError("Closed or mismatched trace", non_retryable=True)
            return await workflow.execute_activity("persist_event", event, start_to_close_timeout=timedelta(seconds=30), schedule_to_close_timeout=timedelta(minutes=5))

    @workflow.update
    async def finish(self):
        async with self.lock:
            self.closed = True
