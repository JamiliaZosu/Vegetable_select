"""定义装饰器"""
from flask import g,redirect
#保留数据？
from functools import wraps

#定义一个装饰器用于保护需要登录才能进入的网页
def login_required(func):
    @wraps(func)
    def innner(*args,**kwargs):
        if g.user:
            return func(*args,**kwargs)
        else:
            return redirect("/login")
    return innner