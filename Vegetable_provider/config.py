import os

#在使用falsk中使用session需要再里面配置一个SECRET_KEY，里面的字符串随便写
SECRET_KEY="jiajcaucahcoaoasihj"

#上传图片的配置:
# # 获取当前文件所在目录的绝对路径
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
## 在 BASE_DIR 下创建 media 文件夹路径
MEDIA_DIR=os.path.join(BASE_DIR,"media")

#数据库配置
MYSQL_HOST="localhost"
MYSQL_PORT="3306"
MYSQL_USER="root"
MYSQL_PASSWORD="123456"
MYSQL_DATABASE="vegetable_provider"
SQLALCHEMY_DATABASE_URI=f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"

#邮箱配置
MAIL_SERVER="smtp.qq.com"
MAIL_PORT=465
MAIL_USE_SSL=True
MAIL_USERNAME="jmljz050121@qq.com"
MAIL_PASSWORD="sfonqgohaeyrbiid"
MAIL_DEFAULT_SENDER="jmljz050121@qq.com"