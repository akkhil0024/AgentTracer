import asyncio, os, asyncpg
from temporalio.client import Client
from temporalio.worker import Worker
from .workflow import ProvenanceWorkflow
from .store import Store, DDL

async def main():
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"])
    try:
        await pool.execute(DDL)
        client = await Client.connect(os.getenv("TEMPORAL_ADDRESS","localhost:7233"))
        await Worker(client,task_queue="agenttrace",workflows=[ProvenanceWorkflow],activities=[Store(pool).persist]).run()
    finally:
        await pool.close()

if __name__ == "__main__": asyncio.run(main())
