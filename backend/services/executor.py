"""执行器：根据用例配置发送 HTTP 请求并断言"""
import json
import time
from typing import Any

import httpx

from models import TestCase

# 响应体最大保存长度
MAX_RESPONSE_BODY_LEN = 2000


def run_test_case(case: TestCase) -> dict[str, Any]:
    """
    执行单条用例，返回执行结果（不写库，由调用方落库）。
    返回: passed, actual_status, duration_ms, error_message, response_body
    """
    headers = {}
    if case.headers and case.headers.strip():
        try:
            headers = json.loads(case.headers)
        except json.JSONDecodeError:
            return {
                "passed": False,
                "actual_status": None,
                "duration_ms": None,
                "error_message": "请求头 JSON 格式错误",
                "response_body": None,
            }

    body = None
    if case.body and case.body.strip():
        try:
            body = case.body
            if headers.get("Content-Type", "").find("json") != -1:
                json.loads(case.body)
        except json.JSONDecodeError:
            return {
                "passed": False,
                "actual_status": None,
                "duration_ms": None,
                "error_message": "请求体 JSON 格式错误",
                "response_body": None,
            }

    method = (case.method or "GET").upper()
    url = case.url.strip()
    expected = case.expected_status or 200

    start = time.perf_counter()
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.request(method=method, url=url, headers=headers, content=body)
        duration_ms = int((time.perf_counter() - start) * 1000)
        actual_status = resp.status_code
        passed = actual_status == expected

        try:
            text = resp.text
        except Exception:
            text = ""
        response_body = (text[:MAX_RESPONSE_BODY_LEN] + "..." if len(text) > MAX_RESPONSE_BODY_LEN else text) if text else None

        return {
            "passed": passed,
            "actual_status": actual_status,
            "duration_ms": duration_ms,
            "error_message": None if passed else f"期望状态码 {expected}，实际 {actual_status}",
            "response_body": response_body,
        }
    except httpx.TimeoutException as e:
        duration_ms = int((time.perf_counter() - start) * 1000)
        return {
            "passed": False,
            "actual_status": None,
            "duration_ms": duration_ms,
            "error_message": f"请求超时: {e}",
            "response_body": None,
        }
    except Exception as e:
        duration_ms = int((time.perf_counter() - start) * 1000)
        return {
            "passed": False,
            "actual_status": None,
            "duration_ms": duration_ms,
            "error_message": str(e),
            "response_body": None,
        }
