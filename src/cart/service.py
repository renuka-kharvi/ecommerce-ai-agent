from .schema import AddItemToCart
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.User.dependencies import AccessTokenBearer
from sqlmodel import select,desc
from src.database_model.model import Cart,CartItem,Product
from datetime import datetime
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi import status


class CartItemService():
    
    async def get_or_create_cart(self,user_uid:int,session:AsyncSession):
        
        result=await session.execute(select(Cart).where(Cart.user_uid==user_uid))
        cart=result.scalar_one_or_none()
        
        if not cart:
            cart=Cart(user_uid=user_uid)
            session.add(cart)
            await session.commit()
            await session.refresh(cart)
            
        
        return cart
    
    
    async def add_item_to_cart(self,add_cart_data:AddItemToCart,token_data:dict,session:AsyncSession):
        user_uid=token_data["user"].get("uid")
        cart=await self.get_or_create_cart(user_uid=user_uid,session=session)
        #cart_item_id=await self.generate_cart_item_id(session=session)
        cart_id=cart.id
        product_id=add_cart_data.product_id
        quantiy=add_cart_data.quantity
        product=await session.get(Product,product_id)
        if not product or product.stock< quantiy:
            raise ValueError("product not available")
        
        result=await session.execute(select(CartItem).where(CartItem.product_id==product_id).where(CartItem.cart_id==cart_id))
        item=result.scalar_one_or_none()
        if item:
            item.quantity+=quantiy
        else:
            item=CartItem(
                          cart_id=cart_id,
                          product_id=product_id,
                          quantity=quantiy,
                          price=product.price
                          )
            session.add(item)
        cart.updated_at=datetime.now()
        await session.commit()
        
        return item
    
    async def get_cart_items(self,token_data:dict,session:AsyncSession):
        user_uid=token_data["user"].get("uid")
        
        cart=await self.get_or_create_cart(user_uid=user_uid,session= session)
        reslut=await session.execute(select(CartItem).where(CartItem.cart_id==cart.id))
        items=reslut.scalars().all()
        total=sum(item.quantity *item.price for item in items)
        
        return {
            "cart.id":cart.id,
            "items":items,
            "total":total
        }
        
        
    async def get_cart_item_by_id(self,user_uid,session:AsyncSession):
        
        cart=await self.get_or_create_cart(user_uid=user_uid,session= session)
        reslut=await session.execute(select(CartItem).where(CartItem.cart_id==cart.id))
        items=reslut.scalars().all()
        # total=sum(item.quantity *item.price for item in items)
        
        # return {
        #     "cart.id":cart.id,
        #     "items":items,
        #     "total":total
        # }
        return items
        
        
    async def delete_item(self,product_id,token_data:dict, session:AsyncSession):
        user_uid=token_data["user"].get("uid")
        cart=await self.get_or_create_cart(user_uid=user_uid,session=session)
        
        result=await session.execute(select(CartItem).where(CartItem.cart_id==cart.id).where(CartItem.product_id==product_id))
        item=result.scalar_one_or_none()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail={"message":"item not in cart"})
        
        await session.delete(item)
        await session.commit()
        return JSONResponse(status_code=status.HTTP_200_OK,
                            content={"message":"item delted successfully"})
    async def crear_cart(self,token_data:dict,session:AsyncSession):
        user_uid=token_data["user"].get("uid")
        cart=await self.get_or_create_cart(user_uid=user_uid,session=session)
        if not cart:
            return {"message":"cart already empty"}
        
        result=await session.execute(select(CartItem).where(CartItem.cart_id==cart.id))
        items=result.scalars().all()
        for item in items:
            await session.delete(item)
        
        await session.commit()
        return JSONResponse(status_code=status.HTTP_200_OK,
                            content={"message":"cart cleared successfully"})
        
        
        
        
        
        
        