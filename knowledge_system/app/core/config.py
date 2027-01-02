import os
from dotenv import load_dotenv
from pydantic import BaseModel
load_dotenv("../../.env")


# x = os.getenv("POSTGRES_DB")
# print(x)

class Database_Config(BaseModel):
    db_name: str                                = os.getenv("POSTGRES_DB")
    db_user: str                                = os.getenv("POSTGRES_USER")
    db_password: str                            = os.getenv("POSTGRES_PASSWORD")
    db_host: str                                = os.getenv("POSTGRES_HOST")
    db_port: int                                = int(os.getenv("POSTGRES_PORT"))
    db_min_size: int                            = int(os.getenv("POSTGRES_MIN_SIZE"))
    db_max_size: int                            = int(os.getenv("POSTGRES_MAX_SIZE"))
    db_max_inactive_connection_lifetime: int    = int(os.getenv("POSTGRES_MAX_INACTIVE_CONNECTION_LIFETIME"))
    db_command_timeout: int                     = int(os.getenv("POSTGRES_COMMAND_TIMEOUT"))
    db_timeout: int                             = int(os.getenv("POSTGRES_TIMEOUT"))

    @property
    def db_url(self) -> str:
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

db_config = Database_Config()