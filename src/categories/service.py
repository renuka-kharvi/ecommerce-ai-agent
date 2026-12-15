
from .schema import CreateCategoryModel,CategoryResponseModel,CategoryUpdateModel
from src.database_model.model import Categories
from sqlmodel import select,desc
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse

from fastapi import status
from datetime import datetime,timezone


class CategoryService():
    async def generate_category_id(self,session:AsyncSession):
        query=select(Categories.id).order_by(Categories.id.desc()).limit(1)
        result=await session.execute(query)
        last_id = result.scalar_one_or_none()  

        return (last_id or 0) + 1
    
    async def create_category(self,category_data:CreateCategoryModel,session:AsyncSession):
        result=await session.execute(select(Categories).where(Categories.name==category_data.name))
        is_category_exits = result.first()
        if is_category_exits:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail={"message":"category already exits"})
        
        category_dict=category_data.model_dump()
        new_category=Categories(**category_dict)
        new_category.id= await self.generate_category_id(session=session)
        session.add(new_category)
        await session.commit()
        await session.refresh(new_category)
        
        return new_category
    
        
    async def get_category_by_id(self,category_id:int,session:AsyncSession):
        query_staterment=select(Categories).where(Categories.id==category_id)
        result=await session.execute(query_staterment)
        category=result.scalar_one_or_none()
        if not category:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail={"message":"Category not found"})
        
        return category
    
    async def get_all_category(self,session:AsyncSession):
        query=select(Categories).order_by(Categories.id)
        result=await session.execute(query)
        
        return result.scalars().all()
    
    async def update_category(self,id:int,update_data:CategoryUpdateModel,session:AsyncSession):
        category=await self.get_category_by_id(category_id=id,session=session)
        if category is not None:
            update_dic=update_data.model_dump(exclude_unset=True,exclude_none=True)
            for field,value in update_dic.items():
                setattr(category,field,value)
            category.updated_at = datetime.now(timezone.utc)
            #session.add(category)
            try:
                 await session.commit()
            except IntegrityError as e:
              await session.rollback()
              raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category name already exists"
        )
        await session.refresh(category)
        return category
    
    async def delete_category(self,id:int,session:AsyncSession):
        category=await self.get_category_by_id(category_id=id,session=session)
        if category is not None:
            await session.delete(category)
            await session.commit()
            return JSONResponse(status_code=status.HTTP_200_OK,
                                content={"message":"category deleted successfully"})
        
        
            
    
    
    
    
        
        
        
        