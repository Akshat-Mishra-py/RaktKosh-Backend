from pydantic import BaseModel, FilePath, SecretStr, AnyUrl
from typing import Annotated
from configparser import ConfigParser
from dotenv import get_key, find_dotenv

DATABASE_INI_PATH:Annotated[str, FilePath] = get_key(find_dotenv(), "DATABASE_INI_PATH") #type:ignore
config = ConfigParser()
config.read(DATABASE_INI_PATH) 

class DatabaseConfig(BaseModel):
    username :str = config.get("postgresql","POSTGRES_USER")
    password :Annotated[str, SecretStr] = config.get("postgresql","POSTGRES_PASSWORD")
    db:str = config.get("postgresql","POSTGRES_DB")
    port:int = config.getint("postgresql", "POSTGRES_PORT")
    url:Annotated[str, AnyUrl] = f"postgresql://{username}:{password}@localhost:{port}/{db}"
    pool_size:int = config.getint("postgresql", "POSTGRES_POOL_SIZE")
    max_overflow:int = config.getint("postgresql", "POSTGRES_MAX_OVERFLOW")