from flask import Flask
from os import urandom
from flask_sqlalchemy import SQLAlchemy

#创建一个Flask应用实例
app = Flask(__name__)

class Config:
    #设置数据库参数
    MYSQL_DIALECT = 'mysql'
    MYSQL_DRIVER = 'pymysql'
    MYSQL_HOST = 'localhost'
    MYSQL_PORT = 3306
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = '123456'
    MYSQL_DB = 'flask_shop'
    MYSQL_CHARSET = 'utf8mb4'

    # 数据库连接URI
    SQLALCHEMY_DATABASE_URI= f'{MYSQL_DIALECT}+{MYSQL_DRIVER}://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset={MYSQL_CHARSET}'

    # 数据库盐
    SECRET_KEY= urandom(24)

    #DEBUG模式
    DEBUG = True

app.config.from_object(Config)

#创建SQLAlchemy数据库实例
db = SQLAlchemy(app)

@app.route('/')
def index():
    return 'Hello World!'



if __name__ == '__main__':
    app.run(debug=True)
