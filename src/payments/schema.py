from pydantic import BaseModel

class PaymentsModel(BaseModel):
    order_id:int
    provider:str

class PaymentVerify(BaseModel):
    order_id:int
    payment_id:int
    status:str
    