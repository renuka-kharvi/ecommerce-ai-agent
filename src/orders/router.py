from fastapi import APIRouter,Depends
from .schema import CheckOutModel
from src.User.dependencies import AccessTokenBearer
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.database_model.main import get_db_session
from .service import OrderService



order_router=APIRouter()
access_token_bearer=AccessTokenBearer()
order_service=OrderService()


@order_router.post("/")
async def order_check_out(checkout_data:CheckOutModel,
                          token_data:dict=Depends(access_token_bearer),
                          session:AsyncSession=Depends(get_db_session)):
    order=await order_service.checkout(checkout_data=checkout_data,token_data=token_data,session=session)
    return order

@order_router.post("/{order_id}/cancel")
async def cancel_order(order_id:int,token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    cancel_order=await order_service.order_cancel(order_id=order_id,token_data=token_data,session=session)
    return cancel_order
    
    