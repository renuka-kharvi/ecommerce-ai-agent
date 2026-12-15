from langchain.tools import tool

from sqlmodel import select
from src.database_model.model import Order,OrderItem
from langchain_core.runnables import RunnableConfig


@tool
async def get_order_status(order_id:int,config: RunnableConfig)->str:
    """get curent status of the order id """

    # config = RunnableConfig.get_current()
    session = config["configurable"]["session"]
    result=await session.execute(select(Order).where(Order.id==order_id))
    order=result.scalar_one_or_none()
    
    if not order:
        return "Order Not found"
    
    return order.status

@tool
async def get_order_details(order_id:int,config: RunnableConfig)->dict:
    "get full order details with items"
    # config = RunnableConfig.get_current()
    session = config["configurable"]["session"]
    result=await session.execute(select(Order).where(Order.id==order_id))
    order=result.scalar_one_or_none()
    
    if not order :
        return {
            "message":"order not found"
        }
    order_items=await session.execute(select(OrderItem).where(OrderItem.order_id==order_id))
    items=order_items.scalars().all()
    return {
        "order_id":order.id,
        "order_status":order.status,
        "total_amount":order.total_amount,
        "items":items
        
            }

