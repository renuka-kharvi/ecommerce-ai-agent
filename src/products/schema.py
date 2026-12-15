from pydantic import BaseModel,Field
from typing import Optional


class CreateProductModel(BaseModel):
    name:str=Field(max_length=100)
    description:str=None
    price:float
    stock:int
    category_id:int
    
class UpdateProductModel(BaseModel):
    name:Optional[str]=Field(None,max_length=100)
    description:Optional[str]=None
    price:Optional[float]=None
    stock:Optional[int]=None
    category_id:Optional[int]=None