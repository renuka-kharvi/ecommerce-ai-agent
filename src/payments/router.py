from fastapi import APIRouter,Depends
from .schema import PaymentsModel
from src.User.dependencies import AccessTokenBearer
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.database_model.main import get_db_session
from .service import PaymentService,PaymentVerify


payment_router=APIRouter()
access_token_bearer=AccessTokenBearer()
payment_service=PaymentService()


@payment_router.post("/initiate",dependencies=[Depends(access_token_bearer)])
async def payment_initiate(data:PaymentsModel,session:AsyncSession=Depends(get_db_session) ):
    initiated_payment=await payment_service.initiate_payment(data=data,session= session)
    
    return initiated_payment

@payment_router.post("/verify",dependencies=[Depends(access_token_bearer)])
async def payment_verification(data:PaymentVerify,session:AsyncSession=Depends(get_db_session)):
    payment_verified=await payment_service.verify_payment(data=data,session=session)
    return payment_verified

