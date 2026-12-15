from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlmodel import select,desc
from .schema import CreateProductModel,UpdateProductModel
from src.database_model.model import Product
from fastapi.exceptions import HTTPException
from fastapi import status,UploadFile
from typing import Optional,List
from datetime import datetime
from fastapi.responses import JSONResponse
from pathlib import Path
import uuid


BASE_DIR=Path("src/uploadFiles/products")


class ProductService():
    async def get_product_by_name(self,name:str,session:AsyncSession):
        is_product_exists=await session.execute(select(Product).where(Product.name==name))
        product=is_product_exists.scalar_one_or_none()
        # if not product:
        #     raise HTTPException(status_code=status.HTTP_409_CONFLICT,
        #                         detail={"message":"product not found"})
        return product
    
    async def generate_product_id(self,session:AsyncSession):
        result=await session.execute(select(Product.id).order_by(Product.id.desc()).limit(1))
        last_id=result.scalar_one_or_none()
        return (last_id or 0)+1
    
        
    async def create_product(self,product_data:CreateProductModel,session:AsyncSession):
        
        product=await self.get_product_by_name(product_data.name,session=session)
        if product is not None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail={"message":"product already exists"})
            
        product_data_dict=product_data.model_dump()
        new_product=Product(**product_data_dict)
        new_product.id=await self.generate_product_id(session=session)
        session.add(new_product)
        await session.commit()
        await session.refresh(new_product)
        return new_product
    
    async def get_all_products(self,category_Id:Optional[int],min_price:Optional[float],max_price:Optional[float],in_stock:Optional[bool],
                               search:Optional[str],session:AsyncSession):
        query=select(Product)
        if category_Id:
            query=query.where(Product.category_id==category_Id)
        if min_price is not None:
            query=query.where(Product.price>=min_price)
        if max_price is not None:
            query=query.where(Product.price<=max_price)
        if in_stock is True:
            query=query.where(Product.stock>0)
        if search:
            query=query.where(Product.name.ilike(f'%{search}%')| Product.description.ilike(f'%{search}%'))
        
        products=await session.execute(query)
        return products.scalars().all()
    
    async def get_product_by_id(self,id:int,session:AsyncSession):
        result=await session.execute(select(Product).where(Product.id==id))
        product=result.scalar_one_or_none()
        if product is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail={"message":"product not found"})
            
        
        return product
    
    async def update_product(self,id:int,update_data:UpdateProductModel,session:AsyncSession):
        product=await self.get_product_by_id(id=id,session=session)
        
        if product:
         update_data_dict=update_data.model_dump(exclude_unset=True)
        
        for field,value in update_data_dict.items():
            setattr(product,field,value)
        product.updated_at=datetime.now()
        
        session.add(product)
        await session.commit()
        await session.refresh(product)
        
        return product
    async def delete_product(self,id:int,session:AsyncSession):
        product=await self.get_product_by_id(id=id,session=session)
        
        if product:
            await session.delete(product)
            await session.commit()
            return JSONResponse(status_code=status.HTTP_200_OK,
                                content={"message":"product deleted successfully"})
            
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail={"message":"error occured while deleting"})
    
    async def upload_file(self,id:int,files:List[UploadFile]):
        product_dir=BASE_DIR/str(id)
        product_dir.mkdir(parents=True,exist_ok=True)
        saved_file=[]
        for file in files:
            file_extention=file.filename.split(".")[-1]
            file_name=f'{uuid.uuid4()}.{file_extention}'
            file_path=product_dir/file_name
            
            with open(file_path,"wb") as buffer:
                buffer.write(await file.read())
                
            saved_file.append(str(file_path))
        return {
            "message":"file uploaded successfully",
            "files":saved_file
        }
        
        
        
        
        
        
        
            
        
        
        
        
        