const BASE = 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || JSON.stringify(err))
  }
  if (res.status === 204) return null
  return res.json()
}

export async function listTestCases() {
  return request('/api/test-cases')
}

export async function getTestCase(id) {
  return request(`/api/test-cases/${id}`)
}

export async function createTestCase(data) {
  return request('/api/test-cases', { method: 'POST', body: JSON.stringify(data) })
}

export async function updateTestCase(id, data) {
  return request(`/api/test-cases/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}

export async function deleteTestCase(id) {
  return request(`/api/test-cases/${id}`, { method: 'DELETE' })
}

/** 执行单条用例，返回 { success, passed, expected_status, actual_status, duration_ms, error_message, message } */
export async function runTestCase(id) {
  return request(`/api/test-cases/${id}/run`, { method: 'POST' })
}

/** 批量执行，body: { case_ids: number[] }，返回 { total, passed, failed, results } */
export async function runBatch(caseIds) {
  return request('/api/test-cases/run-batch', {
    method: 'POST',
    body: JSON.stringify({ case_ids: caseIds }),
  })
}

/** 执行记录列表，用于报告页。可选 limit, case_id */
export async function listExecutionRecords(limit = 100, caseId = null) {
  const params = new URLSearchParams()
  if (limit != null) params.set('limit', String(limit))
  if (caseId != null) params.set('case_id', String(caseId))
  const q = params.toString()
  return request(`/api/execution-records${q ? '?' + q : ''}`)
}

/** 异步批量执行：提交任务，返回 { task_id } */
export async function createBatchTask(caseIds) {
  return request('/api/tasks/run-batch', {
    method: 'POST',
    body: JSON.stringify({ case_ids: caseIds }),
  })
}

/** 查询异步任务状态：{ status, total, done, passed, failed, results? } */
export async function getTaskStatus(taskId) {
  return request(`/api/tasks/${taskId}`)
}
