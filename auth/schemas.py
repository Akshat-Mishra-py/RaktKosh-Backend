from pydantic import BaseModel, EmailStr
from dotenv import get_key
from datetime import datetime, timedelta, timezone


ENV_PATH = ".env"

def convert_to_float(key="")->float:
    num =  get_key(ENV_PATH, key)
    if key is None:
        return 0
    else:
        return float(num) #type:ignore

class User(BaseModel):
    username:str|None
    email:EmailStr|None

class JWTSetting(BaseModel):
    secret_key : str|None = get_key(ENV_PATH, "JWT_SECRET_KEY") 
    algorithm : str|None = get_key(ENV_PATH, "JWT_ALGORITHM")
    ttl : float = convert_to_float(key = "JWT_TTL")

    
class LoginResponse(BaseModel):
    user:User
    access_token:str
    token_type:str