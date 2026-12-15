from fastapi import APIRouter ,Depends
from .schema import CreateCategoryModel,CategoryResponseModel,CategoryUpdateModel
from src.database_model.main import get_db_session
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.categories.service import CategoryService

category_service=CategoryService()

category_router=APIRouter()


@category_router.post("/",response_model=CategoryResponseModel)
async def create_categorys(create_data:CreateCategoryModel,session:AsyncSession=Depends(get_db_session)):
    category=await category_service.create_category(category_data=create_data,session=session)
    return category

@category_router.get("/")
async def get_all_categories(session:AsyncSession=Depends(get_db_session)):
    categories=await category_service.get_all_category(session=session)
    
    return categories

@category_router.get("/{id}",response_model=CategoryResponseModel)
async def get_category_by_ids(id:int,session:AsyncSession=Depends(get_db_session)):
    category=await category_service.get_category_by_id(category_id=id,session=session)
    
    return category

@category_router.patch("/{id}",response_model=CategoryResponseModel)
async def categoryupdate(id:int,update_data:CategoryUpdateModel,session:AsyncSession=Depends(get_db_session)):
    updated_category=await category_service.update_category(id=id,update_data=update_data,session=session)
    return updated_category

@category_router.delete("/{id}")
async def delete_categories(id :int,session:AsyncSession=Depends(get_db_session)):
    deleeted=await category_service.delete_category(id=id,session=session)
    return deleeted

