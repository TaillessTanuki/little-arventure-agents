import asyncio
import asyncpg

from knowledge_system.app.core.config import db_config
from knowledge_system.app.core.db_manager import db


async def main():
    pool = await db._get_pool()

    # 1. Is it connected? Hold two connections and note their server process IDs
    async with pool.acquire() as c1, pool.acquire() as c2:
        assert await c1.fetchval("SELECT 1") == 1
        pids = [c1.get_server_pid(), c2.get_server_pid()]
    print(f"OK: connected, pool size={pool.get_size()}, pids={pids}")

    # 2. Close it
    await db.close()
    assert pool.is_closing(), "pool is not closed"
    assert db._pool is None, "manager still holds the pool"
    print("OK: pool closed")

    # 3. A closed pool must refuse new work
    try:
        async with pool.acquire():
            pass
    except asyncpg.InterfaceError as e:
        print("OK: acquire refused:", e)
    else:
        raise AssertionError("acquired from a closed pool")

    # 4. Ask the server, using a separate connection
    await asyncio.sleep(0.5)  # give the server processes time to exit
    checker = await asyncpg.connect(db_config.db_url)
    try:
        alive = await checker.fetchval(
            "SELECT count(*) FROM pg_stat_activity WHERE pid = ANY($1::int[])", pids
        )
        assert alive == 0, f"{alive} connections still open"
        print("OK: server confirms the connections are gone")
    finally:
        await checker.close()


asyncio.run(main())