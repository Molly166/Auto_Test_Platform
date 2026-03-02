<script setup>
import { ref, onMounted } from 'vue'
import * as api from '../api/testCases.js'

const list = ref([])
const loading = ref(false)
const error = ref('')

async function loadList() {
  loading.value = true
  error.value = ''
  try {
    list.value = await api.listExecutionRecords(100)
  } catch (e) {
    error.value = e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function formatTime(dt) {
  if (!dt) return '—'
  const d = new Date(dt)
  return d.toLocaleString('zh-CN')
}

onMounted(loadList)
</script>

<template>
  <div class="report">
    <div class="toolbar">
      <h2>执行记录</h2>
      <button type="button" class="btn primary" @click="loadList">刷新</button>
    </div>
    <p v-if="error" class="error">{{ error }}</p>
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="list.length === 0" class="empty">暂无执行记录，请先在用例管理中执行用例</div>
    <table v-else class="table">
      <thead>
        <tr>
          <th>时间</th>
          <th>用例</th>
          <th>结果</th>
          <th>期望状态码</th>
          <th>实际状态码</th>
          <th>耗时</th>
          <th>错误信息</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in list" :key="row.id" :class="{ fail: row.passed === 0 }">
          <td class="time">{{ formatTime(row.created_at) }}</td>
          <td>{{ row.test_case_name }}</td>
          <td>
            <span :class="row.passed === 1 ? 'badge pass' : 'badge fail'">
              {{ row.passed === 1 ? '通过' : '失败' }}
            </span>
          </td>
          <td>{{ row.expected_status }}</td>
          <td>{{ row.actual_status ?? '—' }}</td>
          <td>{{ row.duration_ms != null ? row.duration_ms + ' ms' : '—' }}</td>
          <td class="error-msg" :title="row.error_message || ''">
            <span class="error-text">{{ row.error_message || '—' }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.report {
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
.table .time {
  white-space: nowrap;
  font-size: 0.9rem;
}
.table .error-msg {
  max-width: 420px;
  max-height: 160px;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
  color: #e74c3c;
  font-size: 0.9rem;
  vertical-align: top;
}
.table .error-msg .error-text {
  display: block;
  padding: 0.2em 0;
}
.badge {
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.85rem;
}
.badge.pass {
  background: rgba(66, 184, 131, 0.25);
  color: #42b883;
}
.badge.fail {
  background: rgba(231, 76, 60, 0.25);
  color: #e74c3c;
}
.btn.primary {
  background: #646cff;
  border-color: #646cff;
  color: #fff;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
}
.btn.primary:hover {
  background: #535bf2;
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
}
</style>
