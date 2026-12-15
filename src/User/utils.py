from passlib.context import CryptContext
from datetime import timedelta,datetime
import uuid
import jwt
from src.config import config_setting
import logging
from itsdangerous import URLSafeTimedSerializer

password_context=CryptContext(schemes=["bcrypt"])
ACCESS_TOKEN_EXPIRY=3600

def generate_password_hash(password:str):
    return password_context.hash(password) 


def verify_password(plain_password:str,hashed_password:str):
    return password_context.verify(plain_password,hashed_password)


def create_access_token(user_data: dict, expiry: timedelta = None, refresh: bool = False):
    if not isinstance(config_setting.JWT_SECRET_KEY, str) or not config_setting.JWT_SECRET_KEY.strip():
        raise ValueError("JWT_SECRET_KEY is invalid or empty")

    payload = {
        "user": user_data,
        "exp": datetime.utcnow() + (expiry or timedelta(seconds=ACCESS_TOKEN_EXPIRY)),
        "jti": str(uuid.uuid4()),
        "refresh": refresh
    }
    print("JWT KEY = ", repr(config_setting.JWT_SECRET_KEY))

    token = jwt.encode(
        payload=payload,
        key=config_setting.JWT_SECRET_KEY.strip(),
        algorithm=config_setting.ALGORITHM
    )
    print("FINAL TOKEN:", token)
    return token   # PyJWT v2 returns string already



def decode_access_token(token: str) -> dict:
    print("TOKEN RECEIVED BY DECODER =", repr(token))
    try:
        return jwt.decode(
            token,
            key=config_setting.JWT_SECRET_KEY.strip(),
            algorithms=[config_setting.ALGORITHM]
        )
    except Exception as e:
        print("Decode Error:", e)
        return None

seriealizer=URLSafeTimedSerializer(config_setting.JWT_SECRET_KEY,salt="email.Configuration")
def generate_url_safe_token(data:str):
    token=seriealizer.dumps(data)
    return token

def decode_url_safe_token(token:str):
    try:
        token_data=seriealizer.loads(token)
        return token_data
    except Exception as e:
        logging.error(str(e))
    