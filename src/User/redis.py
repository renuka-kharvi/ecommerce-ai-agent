import redis.asyncio as redis
from src.config import config_setting

token_block_list=redis.Redis(
    host=config_setting.REDIS_HOST,
    port=config_setting.REDIS_PORT,
    db=0,
    decode_responses=True
)

async def add_token_blocklist(token_jti:str,expiry:int):
    await token_block_list.set(
        name=token_jti,
        value="",
        ex=expiry
        
    )
async def is_token_blockListed(token_jti:str)->bool:
    backlisted_token=await token_block_list.get(token_jti)
    return backlisted_token is not None
    