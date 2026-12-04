<template>
  <div class="app">
    <header class="topbar">
      <button @click="router.push('/')">Назад</button>
    </header>
    <div class="layout">
      <h1>Кандидаты</h1>
      <ul class="candidates-ul">
        <li v-for="c in candidates" :key="c.id" class="candidate-item">
          <div class="candidate-name">{{ c.name }}</div>
          <div class="candidate-email">{{ c.email }}</div>
          <div class="candidate-phone">{{ c.phone }}</div>
          <div class="candidate-resume">{{ c.resume_text }}</div>
        </li>
      </ul>
      <div v-if="candidates.length === 0" class="empty">Кандидатов нет</div>
    </div>
  </div>
</template>



<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const candidates = ref([])

const fetchCandidates = async () => {
  candidates.value = await request.get('/candidates/')
}

onMounted(() => { fetchCandidates() })
</script>

<style scoped>
.app {
  --bg: #f4f5f7;
  --panel: #ffffff;
  --border: #e5e7eb;
  --text: #1f2937;
  --muted: #6b7280;
  --primary: #2563eb;
  --green: #16a34a;
  --red: #dc2626;
  --radius: 10px;
}
* {
  box-sizing: border-box;
  color: var(--text);
}
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
  font-size: 14px;
}
.topbar {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: var(--panel);
  border-bottom: 1px solid var(--border);
}

button {
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--panel);
  font: inherit;
  cursor: pointer;
  transition: background 0.15s;
  /* color: var(--text); */

}

button:hover {
  background: rgb(228, 228, 228);
}

.layout {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

form {
  background: var(--panel);
  padding: 20px;
  border-radius: 10px;
}

form > * {
  font-size: 16px;
  width: 500px;
}
form > input {
  height: 40px;
  margin-bottom: 10px;
  border: solid 1px black;
  border-radius: 5px;
}
textarea {
  padding: 5px;
  margin-bottom: 10px;
  border: solid 1px black;
  border-radius: 5px;
}

.curr_vacancy_actions {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.btn_delete {
  background: #f8eaea; 
  color: var(--red); 
}

h1 {
  font-size: 22px;
  margin-bottom: 10px;
}

.candidates-ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.candidate-item {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px 16px;
}

.candidate-name {
  font-weight: 600;
  font-size: 16px;
  margin-bottom: 4px;
}

.candidate-email {
  font-size: 13px;
  color: var(--muted);
  margin-bottom: 4px;
}

.candidate-phone {
  font-size: 13px;
  margin-bottom: 4px;
}

.candidate-resume {
  font-size: 13px;
  color: var(--text);
  white-space: pre-wrap;
}

.empty {
  color: var(--muted);
  font-size: 13px;
  margin-top: 12px;
}

</style>

