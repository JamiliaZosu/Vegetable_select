from exts import db
from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import String,Integer,Text,Float,DateTime,ForeignKey
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import datetime
from typing import List


#在数据库创建一个User的表格
class User(db.Model):
    #表格名字
    __tablename__ = "users"
    #表格字段,autoincrement=True表示自动计数id
    id :Mapped[int]=mapped_column(Integer, primary_key=True,autoincrement=True)
   #unique=true 表示这个数据在整个数据库表中不能重复
    email:Mapped[str]=mapped_column(String(50),unique=True)
    username:Mapped[str]=mapped_column(String(50))
    #前面加下划线表示受保护属性
    _password:Mapped[str]=mapped_column(String(255))
    vegetables:Mapped[List["Vegetable"]]=relationship("Vegetable",back_populates="pub_user")

    #priperty装饰器可以将password这个方法装饰成属性
    @property
    def password(self):
        """读取时调用"""
        return self._password

    @password.setter
    #将用户输入的原来的password传入 加密存储到_password
    def password(self,plain_password):
        """写入时被调用，自动加密"""
        self._password=generate_password_hash(plain_password)

    #对密码进行加密|*args 存放所有位置参数,**kwargs 存放所有的关键字参数
    def __init__(self,*args,**kwargs):
        #取出password
        password=kwargs.get("password")
        if password:
            #如果密码存在，就把这个密码从数据库表格中删除
            kwargs.pop("password")
        #相当于self.password(password)
        self.password=password
        #初始化其他的数据
        super().__init__(*args,**kwargs)

    #检查密码
    def check_password(self,plain_password):
        return check_password_hash(self.password,plain_password)

#蔬菜分类系统
class VegetableCategory(db.Model):
    __tablename__ = "vegetable_category"
    id :Mapped[int]=mapped_column(Integer, primary_key=True,autoincrement=True)
    name:Mapped[str]=mapped_column(String(100),unique=True)

    vegetables:Mapped[List["Vegetable"]]=relationship("Vegetable",back_populates="category")

#蔬菜
class Vegetable(db.Model):
    __tablename__ = "vegetable"
    id :Mapped[int]=mapped_column(Integer, primary_key=True,autoincrement=True)
    name:Mapped[str]=mapped_column(String(100),unique=True)
    content:Mapped[str]=mapped_column(Text)
    price:Mapped[float]=mapped_column(Float)
    picture:Mapped[str]=mapped_column(String(200))
    mobile:Mapped[str]=mapped_column(String(20))
    place:Mapped[str]=mapped_column(String(100))
    provider:Mapped[str]=mapped_column(String(100))
    pub_date:Mapped[datetime]=mapped_column(DateTime,default=datetime.now())

    #定义一个和蔬菜分类系统相关联外键
    category_id:Mapped[int]=mapped_column(Integer,ForeignKey("vegetable_category.id"))
    category:Mapped[VegetableCategory]=relationship("VegetableCategory",back_populates="vegetables")

    # 定义一个和用户系统相关联外键
    publish_id:Mapped[int]=mapped_column(Integer,ForeignKey("users.id"))
    pub_user:Mapped[User]=relationship("User",back_populates="vegetables")


class EmailCode(db.Model):
    __tablename__ = "email_code"
    id :Mapped[int]=mapped_column(Integer, primary_key=True,autoincrement=True)
    email:Mapped[str]=mapped_column(String(100))
    code:Mapped[str]=mapped_column(String(10))
    #创建的时间——非常重要，因为使用他来进行比较，验证码什么时候过期
    create_time:Mapped[datetime]=mapped_column(DateTime,default=datetime.now())

















