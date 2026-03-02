"""初始化数据库：创建表"""
from database import engine, Base
from models import TestCase

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("表创建完成")
