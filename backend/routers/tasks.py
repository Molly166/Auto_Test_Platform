"""异步任务：创建批量执行任务、查询进度"""
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Task, TestCase, ExecutionRecord
from schemas import RunBatchRequest, TaskCreateResponse, TaskStatusResponse, RunBatchItemResult
from tasks import run_batch_task

router = APIRouter(prefix="/api/tasks", tags=["异步任务"])


@router.post("/run-batch", response_model=TaskCreateResponse)
def create_run_batch(data: RunBatchRequest, db: Session = Depends(get_db)):
    """提交批量执行任务（异步）：写入任务表并投递到 Celery 队列，立即返回 task_id"""
    if not data.case_ids:
        raise HTTPException(status_code=400, detail="case_ids 不能为空")
    case_ids = list(dict.fromkeys(data.case_ids))
    task = Task(
        status="pending",
        case_ids=json.dumps(case_ids),
        total=len(case_ids),
        done=0,
        passed=0,
        failed=0,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    run_batch_task.delay(task.id)
    return TaskCreateResponse(task_id=task.id)


@router.get("/{task_id}", response_model=TaskStatusResponse)
def get_task_status(task_id: int, db: Session = Depends(get_db)):
    """查询任务状态与进度；若已完成则附带每条用例的执行结果"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    results = None
    if task.status == "completed" or task.status == "failed":
        records = (
            db.query(ExecutionRecord, TestCase.name)
            .join(TestCase, ExecutionRecord.test_case_id == TestCase.id)
            .filter(ExecutionRecord.task_id == task_id)
            .order_by(ExecutionRecord.id.asc())
            .all()
        )
        results = [
            RunBatchItemResult(
                case_id=r.test_case_id,
                name=name,
                passed=bool(r.passed),
                actual_status=r.actual_status,
                duration_ms=r.duration_ms,
                error_message=r.error_message,
                record_id=r.id,
            )
            for r, name in records
        ]
    return TaskStatusResponse(
        task_id=task.id,
        status=task.status,
        total=task.total,
        done=task.done,
        passed=task.passed,
        failed=task.failed,
        error_message=task.error_message,
        results=results,
    )
