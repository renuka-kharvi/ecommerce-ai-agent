from fastapi import APIRouter,Depends,HTTPException,status
from src.User.schema import UserCreateModel,UserResponseModel,UserUpdateModel,UserLoginModel,PasswordRequestModel,PasswordResetModel
from src.database_model.main import get_db_session
from .service import create_user,get_user_by_email,update_user,delete_user,login,logout,verify_user_email,reset_password_request,reset_password_confirmation
from sqlalchemy.ext.asyncio import AsyncSession
from.dependencies import AccessTokenBearer,RefreshTokenBearer
from datetime import datetime,timezone
from fastapi.responses import JSONResponse
from .utils import create_access_token



user_router=APIRouter()
access_token_bearer=AccessTokenBearer()

@user_router.post("/signup",response_model=UserResponseModel)
async def create_users(user_data:UserCreateModel,session:AsyncSession=Depends(get_db_session)):
    user=await create_user(user_data=user_data,session=session)
    return user

@user_router.get("/verify_email/{token}")
async def veify_emails(token:str,session:AsyncSession=Depends(get_db_session)):
    verified=await verify_user_email(token=token,session=session)
    return verified



@user_router.patch("/{uid}",response_model=UserResponseModel)
async def update_users(uid:int,update_data:UserUpdateModel,session:AsyncSession=Depends(get_db_session),token_data:dict=Depends(access_token_bearer)):
    updated_user=await update_user(uid=uid,update_data=update_data,session=session)
    return updated_user

@user_router.delete("/{uid}",response_model=None)
async def delete_users(uid:int,session:AsyncSession=Depends(get_db_session),token_data:dict=Depends(access_token_bearer)):
    deleted_user=await delete_user(uid=uid,session=session)
    return deleted_user
@user_router.post("/login")
async def login_user(login_data:UserLoginModel,session:AsyncSession=Depends(get_db_session)):
    access_token=await login(login_data=login_data,session=session)
    return access_token

@user_router.get("/me")
async def get_user_profile(token_data: dict = Depends(AccessTokenBearer())):
    return token_data

# -------------------- TOKEN ROUTES (specific) --------------------
@user_router.get("/token/refresh")
async def refresh_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(user_data=token_details["user"])
        return {"access_token": new_access_token}

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={"message": "Refresh token expired, please login again"}
    )


@user_router.post("/logout")
async def logout_user(token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    
   logout_user= await logout(token_details=token_data,session=session)
   return logout_user

@user_router.post("/logout/all")
async def logout_all_user(token_data:dict=Depends(RefreshTokenBearer()),session:AsyncSession=Depends(get_db_session)):
    
   logout_user= await logout(token_details=token_data,session=session)
   return logout_user

@user_router.post("/password_reset_request")
async def password_reset_request(pasword_reset_data:PasswordRequestModel,session:AsyncSession=Depends(get_db_session)):
    reset_reponse=await reset_password_request(passsowrd_request_data=pasword_reset_data,sesssion=session)
    return reset_reponse

@user_router.get("/reset_password_confirm/{token}")
async def password_reset_confirms(token:str,password_update_data:PasswordResetModel,session:AsyncSession=Depends(get_db_session)):
    password_reset=await reset_password_confirmation(token=token,password_update=password_update_data,session=session)
    return password_reset

# -------------------- NORMAL ROUTES --------------------
@user_router.get("/{email}", response_model=UserResponseModel)
async def get_user_by_emails(email: str, session: AsyncSession = Depends(get_db_session), token_data: dict = Depends(access_token_bearer)):
    user = await get_user_by_email(email=email, session=session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"message": "User not found"}
        )
    return user