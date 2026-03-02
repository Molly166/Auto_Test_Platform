"""用例 CRUD 接口 + 执行"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import TestCase, ExecutionRecord
from schemas import (
    TestCaseCreate,
    TestCaseUpdate,
    TestCaseResponse,
    ExecutionRecordResponse,
    RunResultResponse,
    RunBatchRequest,
    RunBatchResponse,
    RunBatchItemResult,
)
from services.executor import run_test_case

router = APIRouter(prefix="/api/test-cases", tags=["用例"])


@router.get("", response_model=list[TestCaseResponse])
def list_test_cases(db: Session = Depends(get_db)):
    """获取用例列表"""
    return db.query(TestCase).order_by(TestCase.id.desc()).all()


@router.get("/{case_id}", response_model=TestCaseResponse)
def get_test_case(case_id: int, db: Session = Depends(get_db)):
    """获取单个用例"""
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")
    return case


@router.post("", response_model=TestCaseResponse)
def create_test_case(data: TestCaseCreate, db: Session = Depends(get_db)):
    """创建用例"""
    case = TestCase(**data.model_dump())
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.put("/{case_id}", response_model=TestCaseResponse)
def update_test_case(case_id: int, data: TestCaseUpdate, db: Session = Depends(get_db)):
    """更新用例"""
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(case, k, v)
    db.commit()
    db.refresh(case)
    return case


@router.delete("/{case_id}")
def delete_test_case(case_id: int, db: Session = Depends(get_db)):
    """删除用例"""
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")
    db.delete(case)
    db.commit()
    return {"message": "删除成功"}


@router.post("/run-batch", response_model=RunBatchResponse)
def run_batch(data: RunBatchRequest, db: Session = Depends(get_db)):
    """批量执行用例"""
    if not data.case_ids:
        return RunBatchResponse(total=0, passed=0, failed=0, results=[])
    cases = db.query(TestCase).filter(TestCase.id.in_(data.case_ids)).all()
    id_to_case = {c.id: c for c in cases}
    results = []
    passed_count = 0
    for cid in data.case_ids:
        case = id_to_case.get(cid)
        if not case:
            continue
        result = run_test_case(case)
        record = ExecutionRecord(
            test_case_id=cid,
            passed=1 if result["passed"] else 0,
            expected_status=case.expected_status,
            actual_status=result.get("actual_status"),
            duration_ms=result.get("duration_ms"),
            error_message=result.get("error_message"),
            response_body=result.get("response_body"),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        if result["passed"]:
            passed_count += 1
        results.append(
            RunBatchItemResult(
                case_id=cid,
                name=case.name,
                passed=result["passed"],
                actual_status=result.get("actual_status"),
                duration_ms=result.get("duration_ms"),
                error_message=result.get("error_message"),
                record_id=record.id,
            )
        )
    return RunBatchResponse(
        total=len(results),
        passed=passed_count,
        failed=len(results) - passed_count,
        results=results,
    )


@router.post("/{case_id}/run", response_model=RunResultResponse)
def run_test_case_api(case_id: int, db: Session = Depends(get_db)):
    """执行单条用例：发请求、断言、写入执行记录并返回结果"""
    case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="用例不存在")

    result = run_test_case(case)
    record = ExecutionRecord(
        test_case_id=case_id,
        passed=1 if result["passed"] else 0,
        expected_status=case.expected_status,
        actual_status=result.get("actual_status"),
        duration_ms=result.get("duration_ms"),
        error_message=result.get("error_message"),
        response_body=result.get("response_body"),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return RunResultResponse(
        success=result["passed"],
        record_id=record.id,
        passed=result["passed"],
        expected_status=case.expected_status,
        actual_status=result.get("actual_status"),
        duration_ms=result.get("duration_ms"),
        error_message=result.get("error_message"),
        message="通过" if result["passed"] else (result.get("error_message") or "失败"),
    )


@router.get("/{case_id}/records", response_model=list[ExecutionRecordResponse])
def list_execution_records(case_id: int, db: Session = Depends(get_db)):
    """获取某用例的执行记录列表"""
    if not db.query(TestCase).filter(TestCase.id == case_id).first():
        raise HTTPException(status_code=404, detail="用例不存在")
    records = (
        db.query(ExecutionRecord)
        .filter(ExecutionRecord.test_case_id == case_id)
        .order_by(ExecutionRecord.id.desc())
        .limit(50)
        .all()
    )
    return records
