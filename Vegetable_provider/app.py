from flask import Flask,render_template,request,jsonify,redirect,session,g,send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate, check
from pyexpat.errors import messages
from models import VegetableCategory,Vegetable,User,EmailCode
import config
from exts import db,migrate,mail
from flask_mail import Mail,Message
import random,string
from datetime import datetime,timedelta
import commands
from decorators import login_required
import uuid
import os
from dlmodel import predict


app=Flask(__name__)
app.config.from_object(config)
# 初始化扩展（必须在 app 创建之后，路由定义之前）
db.init_app(app)
migrate.init_app(app,db)
mail.init_app(app)

#导入commands.py,创建命令,前面相当于调用了一个装饰器@app.cli.command("init-category")
app.cli.command("init-category")(commands.init_vegetable_category)


#使用两个钩子函数
@app.before_request
def before_request():
    #先看seesion中有没有user_id，如果有就给他从数据库中取出来
    user_id=session.get("user_id")
    if user_id:
        user=db.session.get(User,user_id)
        #"g"是flask里的一个特殊的变量，他是每次用户访问时的线程全局变量，能作为全局变量贯穿整个线程。
        g.user=user
    else:
        g.user=None

@app.context_processor
def context_processor():
    categories=db.session.scalars(db.select(VegetableCategory)).all()
    return {
        'user':g.user,
        "categories": categories
    }

#首页
@app.route('/')
def index():
    #规定好：提前传递category参数，通过 query string（提前传递字符串）的形式
    category_id=request.args.get("category",type=int)
    if category_id:
        stmt=db.select(Vegetable).where(Vegetable.category_id == category_id)
    else:
        stmt=db.select(Vegetable)
    #使用.order_by（）来进行排序，.all()来将他转换为列表
    vegetables=db.session.scalars(stmt.order_by(Vegetable.pub_date.desc())).all()
    return render_template('index.html',vegetables=vegetables,category_id=category_id)

#登录
@app.route('/login',methods=["GET","POST"])
def login():
    if request.method=="GET":
        return render_template("login.html")
    else:
        email=request.form.get("email")
        password=request.form.get("password")
        #表单中的“记住我”
        remember=request.form.get("remember")
        user=db.session.scalar(db.select(User).where(User.email==email))
        if user and user.check_password(password):
            session["user_id"]=user.id
            if remember:
                #设置permanent=True,表示这些信息在31天以后才会过期
                session.permanent=True
            return redirect("/")
        else:
            print("邮箱或密码错误！")
            return redirect("/login")
#退出登录
@app.post('/logout')
def logout():
    session.clear()
    return redirect("/")

#发布
@app.route('/pub',methods=["GET","POST"])
@login_required
def pub():
    if request.method=="GET":
        categories = db.session.scalars(db.select(VegetableCategory)).all()
        return render_template('pub.html',categories=categories)
    else:
        picture=request.form.get("picture")
        category_id=request.form.get("category")
        name=request.form.get("name")
        content=request.form.get("content")
        price=request.form.get("price")
        place=request.form.get("place")
        provider=request.form.get("provider")
        mobile=request.form.get("mobile")

        vegetable=Vegetable(
            picture=picture,
            category_id=category_id,
            name=name,
            content=content,
            price=price,
            place=place,
            provider=provider,
            mobile=mobile,
            publish_id=g.user.id,
        )

        db.session.add(vegetable)
        db.session.commit()

        return redirect("/")

#上传图片
@app.route('/upload/picture', methods=['GET', 'POST'])
def upload_picture():
    #首先让用户上传图片时，图片的name=picture
    picture=request.files.get("picture")
    #重新给图片命名   asa.jpg-->['asa','jpg']
    ext=picture.filename.split(".")[-1]
    filename=f"{uuid.uuid4()}.{ext}"
    picture_path=os.path.join(app.config ['MEDIA_DIR'],filename)
    picture.save(picture_path)
   # return jsonify({"result":True,"filename":None})

    #预测蔬菜分类
    category_name=predict(picture_path)
    category=db.session.scalar(db.select(VegetableCategory).where(VegetableCategory.name==category_name))

    return jsonify({
        "result":True,
        "filename":filename,
        "picture_url": f"/media/{filename}",  # 返回可访问的URL
        "category":{"id":category.id,"name":category.name},
    })

 #用于将图片返回给前端
@app.route('/media/<filename>')
def media(filename):
    return send_from_directory(config.MEDIA_DIR,filename)

#详情页面
@app.route('/detail/<int:id>')
def detail(id):
    vegetable=db.session.get(Vegetable,id)
    return render_template('detail.html',vegetable=vegetable)

#注册
@app.route('/register',methods={"GET","POST"})
def register():
    if request.method=="GET":
        return render_template('register.html')
    elif request.method=="POST":
        email=request.form.get("email")
        username=request.form.get("username")
        password=request.form.get("password")
        code=request.form.get("code")
        code_model=db.session.scalar(db.select(EmailCode).where(EmailCode.code==code,EmailCode.email==email))
        #进行判断。验证码发送后超过3分钟作废
        if not code_model or (datetime.now()-code_model.create_time)>timedelta(minutes=3):
            return jsonify({"result":False,"massege":"验证码错误❌！请输入正确的验证码！"})
        #如果都正确，读进user数据库
        user=User(username=username,email=email,password=password)
        db.session.add(user)
        db.session.commit()
        return jsonify({"result":True,"message":None})


@app.route('/email/code')
def get_email_code():
    email=request.args.get('email')
    if not email:
        return jsonify({"result":False,"message":"请输入正确的邮箱"})
    #生成验证码
    sourse=string.digits
    code="".join(random.sample(sourse,4))
    messages=Message(
        subject="[小美蔬菜供应商]注册验证码",
        recipients=[email],
        body=f"[小美蔬菜供应商]注册验证码是：{code}。请注意不要传送给别人"
    )
    #发送验证码并对发送过来的验证码进行异常处理
    try:
        mail.send(messages)
    except Exception as e:
        return jsonify({"result":False,"message":str(e)})

    #保存验证码：通常使用 memcacheg/redis 保存短暂的数据,但是我们直接创建了一个EmailCode的表格来存储
    code_model=EmailCode(code=code,email=email)
    db.session.add(code_model)
    db.session.commit()
    return jsonify({"result":True,"message":None})


if __name__=='__main__':
    app.run(debug=True)
