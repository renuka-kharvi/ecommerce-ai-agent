from .schema import CheckOutModel
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.cart.service import CartItemService
from src.products.service import ProductService
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi import status
from src.database_model.model import OrderItem,Order,OrderStatus,RefundStatus,PaymentStatus
from sqlmodel import select

cart_service=CartItemService()
product_service=ProductService()

class OrderService():

   async def checkout(self,checkout_data:CheckOutModel,token_data:dict,session:AsyncSession):
       
       user_uid=token_data["user"].get("uid")
       cart_items=await cart_service.get_cart_item_by_id(user_uid=user_uid,session=session)
       
       if not cart_items:
           raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                               detail={
                                   "message":"item not found in cart"
                               })
    
       total=0
       order_items=[]
        
       for car_item in cart_items:
           product=await product_service.get_product_by_id(car_item.product_id,session=session)
           
           if product.stock< car_item.quantity:
               raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={
                   "message":"out of stock"
               })
           subtotal= product.price * car_item.quantity                    
           total+=subtotal
           
           order_items.append(OrderItem(product_id=product.id,product_name=product.name,
                                        unit_price=product.price,quantity=car_item.quantity,subtotal=subtotal))
           product.stock-=car_item.quantity
       
       order=Order(user_id=user_uid,
                   total_amount=total,
                   shipping_address=checkout_data.shipping_address,
                   city=checkout_data.city,
                   state=checkout_data.state,
                   postal_code=checkout_data.postal_code,
                   country=checkout_data.country,
                   )
       session.add(order)
       await session.flush()
       
       for order_item in order_items:
           order_item.order_id=order.id
           session.add(order_item)
        
       for car_item in cart_items:
           await session.delete(car_item)
       
       await session.commit()
       return {
           "order_id":order.id,
           "total":total,
           "shipping address":checkout_data.shipping_address,
           "message":"order placed successfully"
           
       }
    
   async def get_order(self,order_id:int,session:AsyncSession):
       order_query=select(Order).where(Order.id==order_id)
       order=await session.execute(order_query)
       return order.scalar_one_or_none()
       
   async def order_cancel(self,order_id:int, token_data:dict,session:AsyncSession):
       user_id=token_data["user"].get("uid")
       order=await self.get_order(order_id=order_id,session=session)
       if order.user_id!=user_id:
           raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail={
               "message":"order not found"
           })
       if order.status not in [OrderStatus.CONFIRMED,OrderStatus.PENDING]:
           raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={
               "message":"order can not be cancelled"
           })
           
       if order.status==OrderStatus.CONFIRMED and order.payment_status==PaymentStatus.PAID:
           order.status=OrderStatus.CANCELLED  
           order.refund_status=RefundStatus.INITIATED
           
       elif order.status== OrderStatus.PENDING:
           order.status=OrderStatus.CANCELLED  
            
       session.add(order)
       await session.commit()
       return JSONResponse(status_code=status.HTTP_200_OK,content=
                           {"message":f'order {order_id} is concelled successfully'})
       
        