from fastapi import APIRouter,Depends,Query,UploadFile,File
from src.User.dependencies import admin_required
from.schema import CreateProductModel,UpdateProductModel
from sqlalchemy.ext.asyncio.session import AsyncSession
from .service import ProductService
from src.database_model.main import get_db_session
from typing import Optional,List



product_router=APIRouter()
product_service=ProductService()

@product_router.post("/",dependencies=[Depends(admin_required)])
async def create_products(product_data:CreateProductModel,session:AsyncSession=Depends(get_db_session)):
    product= await product_service.create_product(product_data=product_data,session= session)
    return product

@product_router.get("/",dependencies=[Depends(admin_required)])
async def get_products(category_id:Optional[int]=Query(None,description="Filter by category"),
                       min_price:Optional[float]=Query(None),
                       max_price:Optional[float]=Query(None),
                       in_stock:Optional[bool]=Query(None),
                       search:Optional[str]=Query(None)
                       ,session:AsyncSession=Depends(get_db_session)):
    
    products=await product_service.get_all_products(category_Id=category_id,min_price=min_price,max_price=max_price,in_stock=in_stock,search=search,
                                                    session=session)
    return products
@product_router.get("/{id}",dependencies=[Depends(admin_required)])
async def get_products_by_id(id:int,session:AsyncSession=Depends(get_db_session)):
    product=await product_service.get_product_by_id(id=id,session=session)
    return product

@product_router.put("/{id}",dependencies=[Depends(admin_required)])
async def update_all(id:int,update_data:UpdateProductModel,session:AsyncSession=Depends(get_db_session)):
    updated_product=await product_service.update_product(id=id, update_data=update_data,session=session)
    return updated_product

@product_router.patch("/{id}",dependencies=[Depends(admin_required)])
async def update_product(id:int,update_data:UpdateProductModel,session:AsyncSession=Depends(get_db_session)):
    updated_product=await product_service.update_product(id=id, update_data=update_data,session=session)
    return updated_product

@product_router.delete("/{id}",dependencies=[Depends(admin_required)])
async def delete_products(id:int,session:AsyncSession=Depends(get_db_session)):
    deleted_product=await product_service.delete_product(id=id,session=session)
    return deleted_product

@product_router.post("/{id}/images",dependencies=[Depends(admin_required)])
async def upload_files(id:int,files:List[UploadFile]=File(...)):
    upload=await product_service.upload_file(id=id,files=files)
    return upload

@product_router.get("/{product_id}/images")
async def get_product_images(product_id: int):
    return {"images": []}








