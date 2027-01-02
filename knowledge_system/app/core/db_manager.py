import asyncio
import asyncpg
import logging
from typing import Optional
from contextlib import asynccontextmanager
from knowledge_system.app.core.config import db_config

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# Database
# --------------------------------------------------------------------------- #
class Database_Manager:
    def __init__(self):
        self._pool: Optional[asyncpg.Pool]                       = None
        self._lock: Optional[asyncio.Lock]                      = None
        self._main_loop: Optional[asyncio.AbstractEventLoop]    = None

    def _get_lock(self) -> asyncio.Lock:
        if self._lock is None:
            self._lock = asyncio.Lock()
        return self._lock

    async def _get_pool(self) -> asyncpg.Pool:
        if self._pool is not None:
            return self._pool
        async with self._get_lock():
            if self._pool is None:
                self._pool = await asyncpg.create_pool(
                    database=db_config.db_name,
                    user=db_config.db_user,
                    password=db_config.db_password,
                    host=db_config.db_host,
                    port=db_config.db_port,
                    min_size=db_config.db_min_size,
                    max_size=db_config.db_max_size,
                    max_inactive_connection_lifetime=db_config.db_max_inactive_connection_lifetime,
                    command_timeout=db_config.db_command_timeout,
                    timeout=db_config.db_command_timeout,
                )
            return self._pool

    async def close(self):
        if self._pool is not None:
            await self._pool.close()
            self._pool = None
            log.info("Closing database pool")

    def set_main_loop(self, loop: asyncio.AbstractEventLoop):
        self._main_loop = loop

    @asynccontextmanager
    async def get_connection(self):
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            yield conn

    async def fetch_Buku_Ready_Stock(self):
        "Fetch data from table Buku_Ready_Stock"
        async with self.get_connection() as conn:
            rows = await conn.fetch(
                """
                SELECT brc.judul_buku, brc.penerbit, brc.jumlah, brc.harga_normal, 
                brc.fixed_price, brc.diskon_20_persen, brc.harga_beli FROM buku_ready_stock AS brc
                """
            )
            books   = [(r["judul_buku"], r["penerbit"], r["jumlah"], r["harga_normal"],
                      r["fixed_price"], r["diskon_20_persen"], r["harga_beli"]) for r in rows]

            meta    = {
                r["judul_buku"]: {
                    "penerbit": r["penerbit"],
                    "jumlah": r["jumlah"],
                    "harga_normal": r["harga_normal"],
                    "fixed_price": r["fixed_price"],
                    "diskon_20_persen": r["diskon_20_persen"],
                    "harga_beli": r["harga_beli"],
                }
                for r in rows
            }
            return books, meta

db = Database_Manager()