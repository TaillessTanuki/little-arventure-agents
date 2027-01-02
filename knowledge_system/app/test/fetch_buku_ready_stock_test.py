import asyncio

from knowledge_system.app.core.db_manager import db


async def main():
    try:
        books, meta = await db.fetch_Buku_Ready_Stock()
        print(f"rows: {len(books)}, unique titles: {len(meta)}")

        for book in books[:5]:  # show the first 5
            print(book)

        async with (await db._get_pool()).acquire() as conn:
            total = await conn.fetchval("SELECT count(*) FROM buku_ready_stock")
        assert len(books) == total, f"fetched {len(books)}, table has {total}"
        print("OK: row count matches")
    finally:
        await db.close()


asyncio.run(main())