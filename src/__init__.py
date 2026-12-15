from fastapi import FastAPI
from src.User.router import user_router
from src.User.schema import UserCreateModel,UserResponseModel
from src.categories.router import category_router
from src.products.router import product_router
from src.cart.router import cart_router
from src.orders.router import order_router
from src.payments.router import payment_router
from src.AI.ai_router import ai_router

version="v1"

app=FastAPI(
    title="ecomerce",
    description="REST API for ecomerce application",
    version=version
)

app.include_router(user_router,prefix=f'/api/{version}/user',tags=["user"])
app.include_router(category_router,prefix=f'/api/{version}/category',tags=["Caregory"])
app.include_router(product_router,prefix=f'/api/{version}/product',tags=["product"])
app.include_router(cart_router,prefix=f'/api/{version}/cart',tags=["cart"])
app.include_router(order_router,prefix=f'/api/{version}/order',tags=["orders"])
app.include_router(payment_router,prefix=f'/api/{version}/payment',tags=["payments"])
app.include_router(ai_router,prefix=f'/api/{version}/agent',tags=["agent"])