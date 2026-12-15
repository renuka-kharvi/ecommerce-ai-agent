from fastapi.security import HTTPBearer
from fastapi import Request, status,Depends
from fastapi.exceptions import HTTPException
from fastapi.security.http import HTTPAuthorizationCredentials
from .utils import decode_access_token
from src.User.redis import is_token_blockListed


from sqlmodel.ext.asyncio.session import AsyncSession

from typing import List


class TokenBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        credentials: HTTPAuthorizationCredentials = await super().__call__(request)
        raw_token = credentials.credentials.strip()

        print("\nRAW TOKEN RECEIVED:", raw_token)

        # Extract token correctly
        if raw_token.lower().startswith("bearer "):
            token = raw_token.split(" ", 1)[1].strip()
        else:
            token = raw_token

        print("TOKEN AFTER CLEANING:", token)

        token_data = decode_access_token(token)

        if token_data is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"message": "Invalid or expired token"}
            )
        jti=token_data.get("jti")
        if await is_token_blockListed(jti):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail={
                "message":"token revoked ,please login again"
            })

        self.verify_token_data(token_data)
        return token_data

    def verify_token_data(self, token_data: dict):
        raise NotImplementedError("Subclasses must implement this method")


class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict):
        if token_data.get("refresh") is True:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"message": "Access token required"})


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict):
        if token_data.get("refresh") is not True:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"message": "Refresh token required"})

async def admin_required(token_data:dict=Depends(AccessTokenBearer())):
    is_admin=token_data["user"].get("is_admin")
    if not is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail={"message":"admin previlage required"})
    
    return token_data
                    
