from pydantic import BaseModel,ConfigDict
from datetime import datetime

class CreateCategoryModel(BaseModel):
    name:str
    description:str | None = None
    
class CategoryResponseModel(BaseModel):
    id:int
    name:str
    description:str|None
    created_at:datetime
    updated_at:datetime
    model_config = ConfigDict(from_attributes=True)
    
class CategoryUpdateModel(BaseModel):
    name:str |None = None
    description:str |None=None
    
