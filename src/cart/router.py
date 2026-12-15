from fastapi import APIRouter,Depends
from .schema import AddItemToCart
from src.User.dependencies import AccessTokenBearer
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.database_model.main import get_db_session
from .service import CartItemService


cart_router=APIRouter()
access_token_bearer=AccessTokenBearer()
cart_service=CartItemService()

@cart_router.post("/add")
async def add_to_cart(add_to_cart_item:AddItemToCart,token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    item=await cart_service.add_item_to_cart(add_cart_data=add_to_cart_item,token_data=token_data,session=session)
    return item

@cart_router.get("/")
async def get_cart_item(token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    cart_items=await cart_service.get_cart_items(token_data=token_data,session=session)
    return cart_items


@cart_router.delete("/item/{product_id}")
async def delete_cart_item(product_id:int,token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    deletd_item=await cart_service.delete_item(product_id=product_id,token_data=token_data,session=session)
    return deletd_item

@cart_router.delete("/clear")
async def crear_carts(token_data:dict=Depends(access_token_bearer),session:AsyncSession=Depends(get_db_session)):
    cleared_item=await cart_service.crear_cart(token_data=token_data,session=session)
    return cleared_item


