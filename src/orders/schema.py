from pydantic import BaseModel

class CheckOutModel(BaseModel):
    shipping_address:str
    city:str
    state:str
    postal_code:str
    country:str
    playment_method:str
