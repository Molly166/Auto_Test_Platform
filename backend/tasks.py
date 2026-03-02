"""Celery 异步任务：批量执行用例"""
import json

from celery_app import app
from database import SessionLocal
from models import Task, TestCase, ExecutionRecord
from services.executor import run_test_case


@app.task(bind=True)
def run_batch_task(self, task_id: int):
    """
    在 Worker 中执行批量用例：逐条执行、写执行记录、更新任务进度。
    """
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task or task.status != "pending":
            return {"ok": False, "reason": "task not found or already started"}
        task.status = "running"
        db.commit()

        case_ids = json.loads(task.case_ids)
        task.total = len(case_ids)
        db.commit()

        for cid in case_ids:
            case = db.query(TestCase).filter(TestCase.id == cid).first()
            if not case:
                continue
            result = run_test_case(case)
            record = ExecutionRecord(
                test_case_id=cid,
                task_id=task_id,
                passed=1 if result["passed"] else 0,
                expected_status=case.expected_status,
                actual_status=result.get("actual_status"),
                duration_ms=result.get("duration_ms"),
                error_message=result.get("error_message"),
                response_body=result.get("response_body"),
            )
            db.add(record)
            task.done += 1
            if result["passed"]:
                task.passed += 1
            else:
                task.failed += 1
            db.commit()

        task.status = "completed"
        db.commit()
        return {"ok": True, "task_id": task_id}
    except Exception as e:
        if db:
            try:
                t = db.query(Task).filter(Task.id == task_id).first()
                if t:
                    t.status = "failed"
                    t.error_message = str(e)
                    db.commit()
            except Exception:
                db.rollback()
        raise
    finally:
        db.close()
