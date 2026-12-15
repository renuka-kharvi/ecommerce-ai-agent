from pydantic import BaseModel

class AddItemToCart(BaseModel):
    product_id:int
    quantity:int
    