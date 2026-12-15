from .schema import PaymentsModel,PaymentVerify
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.database_model.model import Order,Payment
from fastapi import HTTPException,status
from src.database_model.model import OrderStatus,PaymentStatus

class PaymentService():
    
    async def initiate_payment(self,data:PaymentsModel,session:AsyncSession):
        order=await session.get(Order,data.order_id)
        
        if not order:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail={"message":"order not found"})
            
        payment=Payment(order_id=order.id,provider=data.provider,amount=order.total_amount)
        payment=Payment(order_id=order.id,provider=data.provider,amount=order.total_amount)
        session.add(payment)
        await session.commit()
        await session.refresh(payment)
        
        return payment
    
    async def verify_payment(self, data:PaymentVerify,session:AsyncSession):
        order=await session.get(Order,data.order_id)
        payment=await session.get(Payment,data.payment_id)
        
        if(data.status=="success"):
            payment.status=PaymentStatus.PAID
            payment.transaction_id="demo_transaction1"
            order.status=OrderStatus.CONFIRMED
            order.payment_status=PaymentStatus.PAID
        else:
            payment.status=PaymentStatus.FAILED
            order.status=OrderStatus.CANCELLED
        await session.commit()
        
        return {
            "order_id":order.id,
            "payment_status":payment.status,
            "order_status":order.status
        }
        