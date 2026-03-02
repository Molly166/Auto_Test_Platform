"""API 请求/响应模型"""
from datetime import datetime
from pydantic import BaseModel


class TestCaseBase(BaseModel):
    name: str
    url: str
    method: str = "GET"
    headers: str | None = None
    body: str | None = None
    expected_status: int = 200


class TestCaseCreate(TestCaseBase):
    pass


class TestCaseUpdate(BaseModel):
    name: str | None = None
    url: str | None = None
    method: str | None = None
    headers: str | None = None
    body: str | None = None
    expected_status: int | None = None


class TestCaseResponse(TestCaseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExecutionRecordResponse(BaseModel):
    id: int
    test_case_id: int
    passed: int
    expected_status: int
    actual_status: int | None
    duration_ms: int | None
    error_message: str | None
    response_body: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class RunResultResponse(BaseModel):
    """单次执行结果（接口返回）"""
    success: bool
    record_id: int
    passed: bool
    expected_status: int
    actual_status: int | None
    duration_ms: int | None
    error_message: str | None
    message: str


class RunBatchRequest(BaseModel):
    case_ids: list[int]


class RunBatchItemResult(BaseModel):
    case_id: int
    name: str
    passed: bool
    actual_status: int | None
    duration_ms: int | None
    error_message: str | None
    record_id: int


class RunBatchResponse(BaseModel):
    total: int
    passed: int
    failed: int
    results: list[RunBatchItemResult]


class ExecutionRecordWithCaseName(BaseModel):
    """执行记录（含用例名，用于报告页）"""
    id: int
    test_case_id: int
    test_case_name: str
    passed: int
    expected_status: int
    actual_status: int | None
    duration_ms: int | None
    error_message: str | None
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- 异步任务 ----------
class TaskCreateResponse(BaseModel):
    task_id: int


class TaskStatusResponse(BaseModel):
    task_id: int
    status: str
    total: int
    done: int
    passed: int
    failed: int
    error_message: str | None
    results: list[RunBatchItemResult] | None = None
