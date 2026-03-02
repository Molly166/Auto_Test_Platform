"""数据模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime

from database import Base


class TestCase(Base):
    """接口测试用例表"""

    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, comment="用例名称")
    url = Column(String(500), nullable=False, comment="请求地址")
    method = Column(String(10), nullable=False, default="GET", comment="请求方法 GET/POST/PUT/DELETE")
    headers = Column(Text, nullable=True, comment="请求头 JSON")
    body = Column(Text, nullable=True, comment="请求体 JSON")
    expected_status = Column(Integer, nullable=False, default=200, comment="期望状态码")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class ExecutionRecord(Base):
    """执行记录表"""

    __tablename__ = "execution_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    test_case_id = Column(Integer, nullable=False, comment="用例 ID")
    task_id = Column(Integer, nullable=True, comment="所属批量任务 ID，单条执行为空")
    passed = Column(Integer, nullable=False, comment="是否通过 1=通过 0=失败")
    expected_status = Column(Integer, nullable=False, comment="期望状态码")
    actual_status = Column(Integer, nullable=True, comment="实际状态码")
    duration_ms = Column(Integer, nullable=True, comment="耗时毫秒")
    error_message = Column(Text, nullable=True, comment="错误信息")
    response_body = Column(Text, nullable=True, comment="响应体摘要，截断存储")
    created_at = Column(DateTime, default=datetime.now)


class Task(Base):
    """异步批量执行任务表"""

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    status = Column(String(20), nullable=False, default="pending", comment="pending/running/completed/failed")
    case_ids = Column(Text, nullable=False, comment="JSON 数组，用例 ID 列表")
    total = Column(Integer, nullable=False, default=0)
    done = Column(Integer, nullable=False, default=0)
    passed = Column(Integer, nullable=False, default=0)
    failed = Column(Integer, nullable=False, default=0)
    error_message = Column(Text, nullable=True, comment="任务级错误信息")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
