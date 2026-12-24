import asyncio
from agenttrace import AgentTrace, Event

async def main():
    sdk = await AgentTrace.connect()
    trace = await sdk.start()
    async with sdk.span(trace,"supervisor","demo-user") as root:
        async with sdk.span(trace,"specialist","demo-user",root) as child:
            await sdk.record(Event(trace_id=trace,span_id=child,parent_span_id=root,agent_id="specialist",actor_id="demo-user",kind="policy.decision",policy_id="read-only-v1",outcome="allow"))
            await sdk.record(Event(trace_id=trace,span_id=child,agent_id="specialist",actor_id="demo-user",kind="data.read",resource="synthetic-customers"))
    await sdk.finish(trace)
    print("http://localhost:8000/traces/"+trace)

if __name__ == "__main__": asyncio.run(main())
