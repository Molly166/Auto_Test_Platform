<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink, RouterView } from 'vue-router'

const backendStatus = ref('检查中...')

onMounted(async () => {
  try {
    const res = await fetch('http://localhost:8000/api/health')
    const data = await res.json()
    backendStatus.value = `后端：${data.status || 'ok'}`
  } catch (e) {
    backendStatus.value = '后端未连接'
  }
})
</script>

<template>
  <div class="app">
    <header class="header">
      <h1>自动化测试平台</h1>
      <nav class="nav">
        <RouterLink to="/" active-class="active">用例管理</RouterLink>
        <RouterLink to="/records" active-class="active">执行记录</RouterLink>
      </nav>
      <span class="backend-status">{{ backendStatus }}</span>
    </header>
    <main class="main">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  margin-bottom: 1rem;
  gap: 1rem;
  flex-wrap: wrap;
}
.header h1 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 600;
}
.nav {
  display: flex;
  gap: 0.5rem;
}
.nav a {
  padding: 0.35rem 0.75rem;
  border-radius: 6px;
  color: inherit;
  text-decoration: none;
}
.nav a:hover {
  background: rgba(255, 255, 255, 0.08);
}
.nav a.active {
  background: rgba(100, 108, 255, 0.3);
  color: #646cff;
}
.backend-status {
  font-size: 0.9rem;
  color: #42b883;
}
.main {
  flex: 1;
}
@media (prefers-color-scheme: light) {
  .header {
    border-bottom-color: rgba(0, 0, 0, 0.08);
  }
  .nav a:hover {
    background: rgba(0, 0, 0, 0.05);
  }
  .nav a.active {
    background: rgba(100, 108, 255, 0.15);
    color: #535bf2;
  }
}
</style>
