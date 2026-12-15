
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlmodel import select,desc
from src.database_model.model import User
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi import status
from .schema import UserCreateModel,UserUpdateModel,UserLoginModel,PasswordRequestModel,PasswordResetModel
from .utils import generate_password_hash,verify_password,create_access_token,generate_url_safe_token,decode_url_safe_token
from datetime import datetime,timedelta
from src.User.redis import add_token_blocklist
from src.email import send_email
from src.config import config_setting

REFRRSH_TOKEN_EXPIRY_DAYS=7



async def get_user_by_email(email:str, session:AsyncSession):
    print(User.email)
    print(email)
    statement=select(User).where(User.email==email)
    result=await session.execute(statement=statement)
    user=result.scalar_one_or_none() 
    print(user)
    # if not user:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
    #                         detail={"message":"user not found"})
    
    return user

async def generate_user_id(session: AsyncSession):
    query = select(User.uid).order_by(User.uid.desc()).limit(1)
    result = await session.execute(query)
    last_id = result.scalars().first()

    if last_id is None:
        return 00000+1

    return last_id + 1

async def create_user(user_data: UserCreateModel, session: AsyncSession):
    user_exists = await get_user_by_email(user_data.email, session)
    if user_exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"message": "email already exists"}
        )

    user_data_dict = user_data.model_dump()
    new_user = User(**user_data_dict)
    new_user.uid = await generate_user_id(session)
    new_user.password_hash = generate_password_hash(user_data.password)
    new_user.is_admin = False
    new_user.is_active = True

    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    url_token=generate_url_safe_token({"email":user_data.email})
    verify_link=f'http://{config_setting.DOMAIN}/api/v1/user/verify_email/{url_token}'
    await send_email(recipients=[user_data.email],
               subject="welcome to Shoping",
               template_name="verify_email.html",
               context={"user_name":user_data.user_name,"url_token":url_token ,"verify_link":verify_link})
    
    return new_user

async def verify_user_email(token:str,session:AsyncSession):
    token_data=decode_url_safe_token(token=token)
    user= await get_user_by_email(email=token_data.get("email"),session= session)
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail={"message":"user not found"})
    
    await update_user(uid=user.uid,update_data={"is_active":True},session=session)
    return JSONResponse(status_code=status.HTTP_200_OK,
                        content={
                            "message":"email successfully verified"
                        })
    

async def get_user_by_id(uid:int,session:AsyncSession):
    query=select(User).where(User.uid==uid)
    result=await session.execute(query)
    return result.scalar_one_or_none()


async def update_user(uid:int,update_data:UserUpdateModel,session:AsyncSession):
    user=await get_user_by_id(uid=uid,session= session)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail={
                                "message":"user not found"
                            })
    if hasattr(update_data, "model_dump"):
        updates=update_data.model_dump(exclude_unset=True)
    else:
        updates=update_data
    for field,value in updates.items():
        if field == "password":
            hashed= generate_password_hash(value)
            setattr(user,"password_hash",hashed)
        else:
            setattr(user,field,value)
    user.updated_at=datetime.now()
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def delete_user(uid:int, session:AsyncSession):
    user=await get_user_by_id(uid=uid,session=session)
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail={
                                "message":"User not found"
                            })
    
    await session.delete(user)
    await session.commit()
    return JSONResponse(status_code=status.HTTP_200_OK,
                        content={
                            "message":f' User {uid} delete successfully'
                        })
async def login(login_data:UserLoginModel,session:AsyncSession):
    email=login_data.email
    password=login_data.password
    user=await get_user_by_email(email=email,session=session)
    if user is not None:
        password_valid=verify_password(password,generate_password_hash(password=password))
        if password_valid:
            access_token=create_access_token(
                user_data={"email":email,"password":password,"is_admin":user.is_admin,"uid":user.uid})
            
            refesh_token=create_access_token(
                user_data={"email":email,"password":password,"is_admin":user.is_admin,"uid":user.uid},
                refresh=True,
                expiry=timedelta(days=REFRRSH_TOKEN_EXPIRY_DAYS))
            return JSONResponse({
                "message":"token generated successfully",
                "access_token":access_token,
                "refresh_token":refesh_token,
                "user":{
                "email":email,
                "uid":str(user.uid)}
            })
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail={"message":"user not found"})


async def logout(token_details:dict,session:AsyncSession):
    jti=token_details.get("jti")
    expiry=token_details.get("exp")
    await add_token_blocklist(jti,expiry=expiry)
    return JSONResponse(status_code=status.HTTP_200_OK,content={
    "message":"user logged out successfully"
    })

async def reset_password_request(passsowrd_request_data:PasswordRequestModel,sesssion:AsyncSession):
    url_token=generate_url_safe_token({"email":passsowrd_request_data.email})
    reset_link=f'http://{config_setting.DOMAIN}/api/v1/user/reset_password_confirm/{url_token}'
    user=await get_user_by_email(passsowrd_request_data.email,session=sesssion)
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail={"message":"user not found"})
    
    await send_email(recipients=[passsowrd_request_data.email],
                     subject="Reset Password",
                     template_name="reset_password.html",
                     context={"user_name":user.user_name,"url_token":url_token,"reset_link":reset_link}
                     )
    return JSONResponse(status_code=status.HTTP_200_OK,
                        content={
                            "message":"password reset link sent to your email"
                        })

async def reset_password_confirmation(token:str,password_update:PasswordResetModel,session:AsyncSession):
    new_password=password_update.password
    confirm_password=password_update.password_confirm
    if new_password!=confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail={"message":"password and confirm password do not match"})
    
    user_data=decode_url_safe_token(token=token)
    user=await get_user_by_email(user_data.get("email"),session=session)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail={"message":"user not found"})
    
    password_reset=await update_user(uid=user.uid,update_data={"password_hash":generate_password_hash(new_password)},session=session)
    return JSONResponse(status_code=status.HTTP_200_OK,
                        content={
                            "message":"password reset successfully"
                        })
    
    
                     
    
    
            
            
    
      

    
    
