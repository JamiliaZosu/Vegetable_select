from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from flask_migrate import Migrate
from sqlalchemy import MetaData
from flask_mail import Mail

#定义命名约定的base类
class Base(DeclarativeBase):
    meta=MetaData(naming_convention={
        #ix:index，索引
        "ix": "ix_%(column_0_label)s",
        #uq:unique，唯一约束
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        #ck:check 检查约束
        "ck": "ck_%(table_name)s_%(column_0_name)s",
        #fk:foreign  外键约束
        "fk": "fk_%(table_name)s_%(column_0_name)s",
        #pk:primary key 主键约束
        "pk": "pk_%(table_name)s"
    })
#创建db对象
db=SQLAlchemy(model_class=Base)
migrate=Migrate()
mail=Mail()