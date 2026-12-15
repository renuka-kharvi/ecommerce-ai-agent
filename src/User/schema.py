from pydantic import BaseModel,EmailStr,Field
from datetime import datetime
from typing import List

class UserCreateModel(BaseModel):
    user_name:str
    first_name:str
    last_name:str
    email:EmailStr
    password:str=Field(max_length=12,min_length=8)

class UserUpdateModel(BaseModel):
    user_name:str | None = None
    first_name:str | None=None
    last_name:str | None=None
    email:EmailStr | None = None
    password:str | None=Field(None,max_length=12,min_length=8)
    is_admin: bool | None = None
    is_active: bool | None = None

    
class UserResponseModel(BaseModel):
    uid: int
    user_name: str
    first_name: str
    last_name: str
    email: EmailStr
    is_admin: bool
    is_active: bool
    create_at:datetime
    updated_at:datetime

    class Config:
        from_attributes = True
class UserLoginModel(BaseModel):
    email:str
    password:str=Field(max_length=12,min_length=8)
    
# class EmailSendModel(BaseModel):
#     email:List[EmailStr]

class PasswordRequestModel(BaseModel):
    email:EmailStr

class PasswordResetModel(BaseModel):
    password:str=Field(max_length=12,min_length=8)
    password_confirm:str=Field(max_length=12,min_length=8)
    
    