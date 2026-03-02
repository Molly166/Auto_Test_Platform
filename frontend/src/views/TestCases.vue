<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import * as api from '../api/testCases.js'

const router = useRouter()
const list = ref([])
const loading = ref(false)
const formVisible = ref(false)
const editingId = ref(null)
const form = ref({
  name: '',
  url: '',
  method: 'GET',
  headers: '',
  body: '',
  expected_status: 200,
})
const error = ref('')
const runLoadingId = ref(null)
const runResult = ref(null)
const runResultVisible = ref(false)
const selectedIds = ref([])
const batchRunning = ref(false)
const batchResult = ref(null)
const batchResultVisible = ref(false)
const batchTaskId = ref(null)
const batchProgress = ref(null)
let batchPollTimer = null

const METHODS = ['GET', 'POST', 'PUT', 'DELETE']
const allSelected = computed(() => list.value.length > 0 && selectedIds.value.length === list.value.length)
const someSelected = computed(() => selectedIds.value.length > 0)

async function loadList() {
  loading.value = true
  error.value = ''
  try {
    list.value = await api.listTestCases()
  } catch (e) {
    error.value = e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function openAdd() {
  editingId.value = null
  form.value = { name: '', url: '', method: 'GET', headers: '', body: '', expected_status: 200 }
  formVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.value = {
    name: row.name,
    url: row.url,
    method: row.method,
    headers: row.headers || '',
    body: row.body || '',
    expected_status: row.expected_status ?? 200,
  }
  formVisible.value = true
}

function closeForm() {
  formVisible.value = false
  editingId.value = null
}

async function submitForm() {
  if (!form.value.name?.trim() || !form.value.url?.trim()) {
    error.value = '请填写名称和 URL'
    return
  }
  error.value = ''
  const payload = {
    name: form.value.name.trim(),
    url: form.value.url.trim(),
    method: form.value.method,
    headers: form.value.headers?.trim() || null,
    body: form.value.body?.trim() || null,
    expected_status: Number(form.value.expected_status) || 200,
  }
  try {
    if (editingId.value) {
      await api.updateTestCase(editingId.value, payload)
    } else {
      await api.createTestCase(payload)
    }
    closeForm()
    await loadList()
  } catch (e) {
    error.value = e.message || '保存失败'
  }
}

async function doDelete(row) {
  if (!confirm(`确定删除用例「${row.name}」？`)) return
  error.value = ''
  try {
    await api.deleteTestCase(row.id)
    await loadList()
  } catch (e) {
    error.value = e.message || '删除失败'
  }
}

async function doRun(row) {
  runLoadingId.value = row.id
  error.value = ''
  runResultVisible.value = false
  try {
    const res = await api.runTestCase(row.id)
    runResult.value = res
    runResultVisible.value = true
  } catch (e) {
    error.value = e.message || '执行失败'
  } finally {
    runLoadingId.value = null
  }
}

function closeRunResult() {
  runResultVisible.value = false
  runResult.value = null
}

function toggleSelectAll() {
  if (allSelected.value) {
    selectedIds.value = []
  } else {
    selectedIds.value = list.value.map((r) => r.id)
  }
}

function toggleSelect(id) {
  const i = selectedIds.value.indexOf(id)
  if (i === -1) selectedIds.value = [...selectedIds.value, id]
  else selectedIds.value = selectedIds.value.filter((x) => x !== id)
}

function isSelected(id) {
  return selectedIds.value.includes(id)
}

async function pollTaskStatus(taskId) {
  const res = await api.getTaskStatus(taskId)
  batchProgress.value = res
  if (res.status === 'completed' || res.status === 'failed') {
    if (batchPollTimer) {
      clearInterval(batchPollTimer)
      batchPollTimer = null
    }
    batchTaskId.value = null
    batchRunning.value = false
    if (res.status === 'completed' && res.results) {
      batchResult.value = {
        total: res.total,
        passed: res.passed,
        failed: res.failed,
        results: res.results,
      }
      batchResultVisible.value = true
      loadList()
    } else if (res.status === 'failed') {
      error.value = res.error_message || '任务执行失败'
    }
    return
  }
}

async function doBatchRun() {
  if (selectedIds.value.length === 0) return
  batchRunning.value = true
  error.value = ''
  batchResultVisible.value = false
  batchProgress.value = null
  const ids = [...selectedIds.value]
  selectedIds.value = []
  try {
    const { task_id } = await api.createBatchTask(ids)
    batchTaskId.value = task_id
    batchProgress.value = { status: 'pending', total: ids.length, done: 0, passed: 0, failed: 0 }
    batchPollTimer = setInterval(() => pollTaskStatus(task_id), 1500)
    await pollTaskStatus(task_id)
  } catch (e) {
    error.value = e.message || '提交任务失败'
    batchRunning.value = false
    batchTaskId.value = null
    if (batchPollTimer) {
      clearInterval(batchPollTimer)
      batchPollTimer = null
    }
  }
}

function closeBatchResult() {
  batchResultVisible.value = false
  batchResult.value = null
}

function goToRecords() {
  closeBatchResult()
  router.push('/records')
}

onMounted(loadList)
</script>

<template>
  <div class="test-cases">
    <div class="toolbar">
      <h2>接口用例管理</h2>
      <div class="toolbar-actions">
        <button
          type="button"
          class="btn batch"
          :disabled="!someSelected || batchRunning"
          @click="doBatchRun"
        >
          {{ batchRunning ? '执行中...' : `批量执行 (${selectedIds.length})` }}
        </button>
        <button type="button" class="btn primary" @click="openAdd">新增用例</button>
      </div>
    </div>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="list.length === 0" class="empty">暂无用例，点击「新增用例」添加</div>
    <table v-else class="table">
      <thead>
        <tr>
          <th class="col-check">
            <input
              type="checkbox"
              :checked="allSelected"
              :indeterminate="someSelected && !allSelected"
              @change="toggleSelectAll"
            />
          </th>
          <th>ID</th>
          <th>名称</th>
          <th>URL</th>
          <th>方法</th>
          <th>期望状态码</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in list" :key="row.id">
          <td class="col-check">
            <input type="checkbox" :checked="isSelected(row.id)" @change="toggleSelect(row.id)" />
          </td>
          <td>{{ row.id }}</td>
          <td>{{ row.name }}</td>
          <td class="url">{{ row.url }}</td>
          <td>{{ row.method }}</td>
          <td>{{ row.expected_status }}</td>
          <td>
            <button
              type="button"
              class="btn small run"
              :disabled="runLoadingId === row.id"
              @click="doRun(row)"
            >
              {{ runLoadingId === row.id ? '执行中...' : '执行' }}
            </button>
            <button type="button" class="btn small" @click="openEdit(row)">编辑</button>
            <button type="button" class="btn small danger" @click="doDelete(row)">删除</button>
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="batchRunning && batchProgress" class="modal progress-modal">
      <div class="modal-content">
        <h3>批量执行中</h3>
        <p class="progress-text">
          已完成 <strong>{{ batchProgress.done }}</strong> / <strong>{{ batchProgress.total }}</strong>，
          通过 <strong class="pass">{{ batchProgress.passed }}</strong>，
          失败 <strong class="fail">{{ batchProgress.failed }}</strong>
        </p>
        <p class="progress-hint">任务已在后台队列执行，请稍候…</p>
      </div>
    </div>

    <div v-if="batchResultVisible && batchResult" class="modal" @click.self="closeBatchResult">
      <div class="modal-content batch-result">
        <h3>批量执行结果</h3>
        <p class="summary">
          共 <strong>{{ batchResult.total }}</strong> 条，
          通过 <strong class="pass">{{ batchResult.passed }}</strong> 条，
          失败 <strong class="fail">{{ batchResult.failed }}</strong> 条
        </p>
        <table class="result-table">
          <thead>
            <tr>
              <th>用例</th>
              <th>结果</th>
              <th>实际状态码</th>
              <th>耗时</th>
              <th>错误</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in batchResult.results" :key="r.case_id" :class="{ fail: !r.passed }">
              <td>{{ r.name }}</td>
              <td><span :class="r.passed ? 'badge pass' : 'badge fail'">{{ r.passed ? '通过' : '失败' }}</span></td>
              <td>{{ r.actual_status ?? '—' }}</td>
              <td>{{ r.duration_ms != null ? r.duration_ms + ' ms' : '—' }}</td>
              <td class="err"><span class="err-text">{{ r.error_message || '—' }}</span></td>
            </tr>
          </tbody>
        </table>
        <div class="form-actions">
          <button type="button" class="btn" @click="closeBatchResult">关闭</button>
          <button type="button" class="btn primary" @click="goToRecords">查看执行记录</button>
        </div>
      </div>
    </div>

    <div v-if="runResultVisible && runResult" class="modal" @click.self="closeRunResult">
      <div class="modal-content run-result">
        <h3 :class="runResult.passed ? 'pass' : 'fail'">
          {{ runResult.passed ? '通过' : '失败' }}
        </h3>
        <dl class="result-dl">
          <dt>期望状态码</dt>
          <dd>{{ runResult.expected_status }}</dd>
          <dt>实际状态码</dt>
          <dd>{{ runResult.actual_status ?? '—' }}</dd>
          <dt>耗时</dt>
          <dd>{{ runResult.duration_ms != null ? runResult.duration_ms + ' ms' : '—' }}</dd>
          <template v-if="runResult.error_message">
            <dt>错误信息</dt>
            <dd class="error-msg full-error">{{ runResult.error_message }}</dd>
          </template>
        </dl>
        <div class="form-actions">
          <button type="button" class="btn primary" @click="closeRunResult">关闭</button>
        </div>
      </div>
    </div>

    <div v-if="formVisible" class="modal" @click.self="closeForm">
      <div class="modal-content">
        <h3>{{ editingId ? '编辑用例' : '新增用例' }}</h3>
        <form @submit.prevent="submitForm" class="form">
          <div class="field">
            <label>名称 *</label>
            <input v-model="form.name" type="text" placeholder="用例名称" required />
          </div>
          <div class="field">
            <label>URL *</label>
            <input v-model="form.url" type="text" placeholder="https://api.example.com/xxx" required />
          </div>
          <div class="field">
            <label>方法</label>
            <select v-model="form.method">
              <option v-for="m in METHODS" :key="m" :value="m">{{ m }}</option>
            </select>
          </div>
          <div class="field">
            <label>期望状态码</label>
            <input v-model.number="form.expected_status" type="number" min="100" max="599" />
          </div>
          <div class="field">
            <label>请求头 (JSON，可选)</label>
            <textarea v-model="form.headers" rows="2" placeholder='{"Content-Type":"application/json"}'></textarea>
          </div>
          <div class="field">
            <label>请求体 (JSON，可选)</label>
            <textarea v-model="form.body" rows="3" placeholder='{"key":"value"}'></textarea>
          </div>
          <div class="form-actions">
            <button type="button" class="btn" @click="closeForm">取消</button>
            <button type="submit" class="btn primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.test-cases {
  text-align: left;
  max-width: 100%;
}
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}
.toolbar h2 {
  margin: 0;
  font-size: 1.5rem;
}
.toolbar-actions {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}
.btn.batch {
  background: rgba(66, 184, 131, 0.2);
  border-color: #42b883;
}
.btn.batch:hover:not(:disabled) {
  background: rgba(66, 184, 131, 0.35);
}
.btn.batch:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.col-check {
  width: 2.5rem;
  text-align: center;
}
.col-check input {
  cursor: pointer;
}
.batch-result .summary { margin: 0 0 1rem 0; }
.batch-result .summary .pass { color: #42b883; }
.batch-result .summary .fail { color: #e74c3c; }
.result-table { width: 100%; border-collapse: collapse; margin-bottom: 1rem; font-size: 0.9rem; }
.result-table th, .result-table td { padding: 0.4rem 0.6rem; border-bottom: 1px solid rgba(255,255,255,0.08); text-align: left; }
.result-table .err { color: #e74c3c; max-width: 320px; max-height: 120px; overflow: auto; white-space: pre-wrap; word-break: break-word; vertical-align: top; }
.result-table .err .err-text { display: block; padding: 0.2em 0; }
.badge.pass { color: #42b883; }
.badge.fail { color: #e74c3c; }
.progress-text { margin: 0.5rem 0; }
.progress-hint { font-size: 0.9rem; color: #888; margin: 0; }
.error {
  color: #e74c3c;
  margin-bottom: 0.5rem;
}
.loading,
.empty {
  color: #888;
  padding: 2rem;
}
.table {
  width: 100%;
  border-collapse: collapse;
  background: var(--table-bg, #1e1e1e);
  border-radius: 8px;
  overflow: hidden;
}
.table th,
.table td {
  padding: 0.6rem 0.8rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.table th {
  text-align: left;
  font-weight: 600;
  color: #aaa;
}
.table .url {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.btn {
  padding: 0.4rem 0.8rem;
  margin-right: 0.4rem;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.05);
  color: inherit;
  cursor: pointer;
  font-size: 0.9rem;
}
.btn:hover {
  background: rgba(255, 255, 255, 0.1);
}
.btn.primary {
  background: #646cff;
  border-color: #646cff;
  color: #fff;
}
.btn.primary:hover {
  background: #535bf2;
}
.btn.small {
  padding: 0.25rem 0.5rem;
  font-size: 0.85rem;
}
.btn.danger:hover {
  background: rgba(231, 76, 60, 0.3);
  border-color: #e74c3c;
}
.btn.run {
  background: rgba(66, 184, 131, 0.2);
  border-color: #42b883;
}
.btn.run:hover:not(:disabled) {
  background: rgba(66, 184, 131, 0.35);
}
.btn.run:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
.run-result h3.pass { color: #42b883; }
.run-result h3.fail { color: #e74c3c; }
.result-dl { text-align: left; margin: 1rem 0; }
.result-dl dt { font-size: 0.85rem; color: #888; margin-top: 0.5rem; }
.result-dl dd { margin: 0.2rem 0 0 0; }
.result-dl .error-msg { color: #e74c3c; }
.result-dl .error-msg.full-error { max-height: 200px; overflow: auto; white-space: pre-wrap; word-break: break-word; }
.modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal-content {
  background: var(--modal-bg, #2a2a2a);
  border-radius: 12px;
  padding: 1.5rem;
  min-width: 400px;
  max-width: 90vw;
  max-height: 90vh;
  overflow: auto;
}
.modal-content h3 {
  margin: 0 0 1rem 0;
  font-size: 1.2rem;
}
.form .field {
  margin-bottom: 1rem;
}
.form label {
  display: block;
  margin-bottom: 0.3rem;
  font-size: 0.9rem;
  color: #aaa;
}
.form input,
.form select,
.form textarea {
  width: 100%;
  padding: 0.5rem;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(0, 0, 0, 0.2);
  color: inherit;
  font-family: inherit;
  box-sizing: border-box;
}
.form textarea {
  resize: vertical;
  min-height: 60px;
}
.form-actions {
  margin-top: 1.2rem;
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}
@media (prefers-color-scheme: light) {
  .table {
    --table-bg: #f5f5f5;
  }
  .table th,
  .table td {
    border-bottom-color: rgba(0, 0, 0, 0.08);
  }
  .table th {
    color: #666;
  }
  .modal-content {
    --modal-bg: #fff;
  }
  .form input,
  .form select,
  .form textarea {
    background: #fff;
    border-color: #ddd;
    color: #213547;
  }
  .form label {
    color: #666;
  }
}
</style>
