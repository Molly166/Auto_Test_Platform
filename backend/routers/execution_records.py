"""执行记录列表（报告页）"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from models import ExecutionRecord, TestCase
from schemas import ExecutionRecordWithCaseName

router = APIRouter(prefix="/api/execution-records", tags=["执行记录"])


@router.get("", response_model=list[ExecutionRecordWithCaseName])
def list_execution_records(
    db: Session = Depends(get_db),
    limit: int = Query(100, ge=1, le=500),
    case_id: int | None = Query(None, description="按用例 ID 筛选"),
):
    """获取执行记录列表（报告页），按时间倒序"""
    q = (
        db.query(ExecutionRecord, TestCase.name)
        .join(TestCase, ExecutionRecord.test_case_id == TestCase.id)
        .order_by(ExecutionRecord.id.desc())
        .limit(limit)
    )
    if case_id is not None:
        q = q.filter(ExecutionRecord.test_case_id == case_id)
    rows = q.all()
    return [
        ExecutionRecordWithCaseName(
            id=r.id,
            test_case_id=r.test_case_id,
            test_case_name=name,
            passed=r.passed,
            expected_status=r.expected_status,
            actual_status=r.actual_status,
            duration_ms=r.duration_ms,
            error_message=r.error_message,
            created_at=r.created_at,
        )
        for r, name in rows
    ]
