from sqlmodel import SQLModel,Field,Column,Relationship
from datetime import datetime
import sqlalchemy.dialects.postgresql as pg
from typing import Optional,List
from sqlalchemy import Column,Integer,Enum as sqlenum
from enum import Enum

class User(SQLModel,table=True):
    __tablename__="users"
    
    uid: int | None = Field(default=None, primary_key=True)
    user_name:str=Field(max_length=50)
    first_name:str
    last_name:str
    email:str=Field(unique=True,index=True)
    is_admin:bool=Field(default=False)
    password_hash:str
    is_active:bool=Field(default=True)
    create_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    cart:List["Cart"]=Relationship(back_populates="user")



class Categories(SQLModel,table=True):
    __tablename__="categories"
    id:int | None=Field(default=None,primary_key=True)
    name:str=Field(max_length=100,index=True,unique=True)
    description:Optional[str]=None
    created_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    products:list["Product"]=Relationship(back_populates="category")
    

class Product(SQLModel,table=True):
    __tablename__="products"
    id:int |None =Field(default=None,primary_key=True)
    name:str=Field(max_length=100,index=True,unique=True)
    description:Optional[str]=None
    price:float=Field(gt=0)
    stock:int=Field(default=0)
    category_id:int=Field(foreign_key="categories.id")
    created_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    category:Categories=Relationship(back_populates="products")

class Cart(SQLModel,table=True):
    __tablename__="carts"
    id:int | None=Field(sa_column=Column(Integer, primary_key=True, autoincrement=True,default=None))
    user_uid:int=Field(foreign_key="users.uid",unique=True)
    created_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    cart_items:List["CartItem"]=Relationship(back_populates="cart")
    user:User=Relationship(back_populates="cart")
    
    
class CartItem(SQLModel,table=True):
    __tablename__="cart_items"
    id:int | None=Field(sa_column=Column(Integer, primary_key=True, autoincrement=True,default=None))
    cart_id:int=Field(foreign_key="carts.id")
    product_id:int=Field(foreign_key="products.id")
    quantity:int=Field(default=1,ge=1)
    price:float
    cart:Optional[Cart]=Relationship(back_populates="cart_items")

class OrderStatus(str,Enum):
    PENDING="PENDING"
    PAID="PAID"
    SHIPPED="SHIPPED"
    DELIVERED="DELIVERED"
    CANCELLED="CANCELLED"
    RETURN_REQUESTED="RETURN_REQUESTED"
    RETURNED="RETURNED"
    CONFIRMED="CONFIRMED"

class PaymentStatus(str,Enum):
    INITIATED="INITIATED"
    SCUCCESS="SUCCESS"
    FAILED="FAILED"
    PENDING="PENDING"
    PAID="PAID"
    
class RefundStatus(str,Enum):
    INITIATED="INITIATED"
    SUCCESS="SUCCESS"
    FAILED="FAILED"

    

    
    
    
class Order(SQLModel,table=True):
    __tablename__="orders"
    id:int|None=Field(sa_column=Column(Integer,primary_key=True,autoincrement=True,default=None))
    user_id:int=Field(foreign_key="users.uid",nullable=False)
    total_amount:float=Field(nullable=False)
    status:OrderStatus=Field(default=OrderStatus.PENDING,sa_column=Column(sqlenum(OrderStatus,native_enum=False),nullable=False))
    shipping_address:str=Field(nullable=False)
    city:str=Field(nullable=False)
    state:str=Field(nullable=False)
    postal_code:str=Field(nullable=False)
    country:str=Field(nullable=False)
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING,sa_column=Column(sqlenum(PaymentStatus,native_enum=False),nullable=False))
    created_at:datetime=Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    refund_status: RefundStatus | None = Field(
    default=None,
    sa_column=Column(
        sqlenum(
            RefundStatus,
            name="refundstatus",
            native_enum=False
        ),
        nullable=True
    )
)    
class OrderItem(SQLModel,table=True):
    __tablename__="order_items"
    id:int|None =Field(sa_column=Column(Integer,primary_key=True,autoincrement=True,default=None))
    order_id:int=Field(foreign_key="orders.id",nullable=False)
    product_id:int=Field(nullable=False)
    product_name:str=Field(nullable=False)
    unit_price:float=Field(nullable=False)
    quantity:int=Field(nullable=False)
    subtotal:float=Field(nullable=False)
    

class Payment(SQLModel,table=True):
    __tablename__="payments"
    id:int |None =Field(sa_column=Column(Integer,primary_key=True,autoincrement=True,default=None))
    order_id:int=Field(foreign_key="orders.id")
    provider:str=Field(nullable=False)
    amount:float=Field(nullable=False)
    status:PaymentStatus=Field(default=PaymentStatus.PENDING,sa_column=Column(sqlenum(PaymentStatus,native_enum=False),nullable=False))
    transaction_id:str|None=None
    
    

    
    