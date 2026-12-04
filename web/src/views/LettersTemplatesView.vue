<template>
  <div class="app">
    <header class="topbar">
      <button @click="router.push('/')">Назад</button>
    </header>
    <div class="layout">
      <form @submit.prevent="handleSave">
        <h1>Редактирование шаблонов</h1>
        <p>Шаблон:</p>
        <select v-model="templateType">
          <option v-for="t in templates" :key="t.type" :value="t.type">{{ t.type }}</option>
        </select>
        <p>Текст шаблона:</p>
        <textarea v-model="templateContent" rows="10"></textarea>
        <div class="curr_vacancy_actions">
          <button type="submit">Сохранить</button>
        </div>
      </form>
    </div>
  </div>
</template>



<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const templateType = ref('invite')
const templateContent = ref('')
const templates = ref([])

const fetchTemplates = async () => {
  templates.value = await request.get('/letters/templates/')
}

const selected = async () => {
  console.log(templateType)
}

const handleSave = async () => {
  try {
    router.push('/')
  } catch (e) {
    alert('Не удалось')
  }
}

const applyTemplate = (type) => {
  const t = templates.value.find((x) => x.type === type)
  templateContent.value = t.content
}

watch(templateType, (type) => applyTemplate(type))

onMounted(() => { fetchTemplates() })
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
}
select {
  height: 40px;
  background: #fff;
  border: 1px solid gray;
  border-radius: 8px;
  margin-bottom: 10px;
  padding: 5px;
}
textarea {
  border: 1px solid gray;
  border-radius: 8px;
  padding: 5px;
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

h2 {
  font-size: 18px;
  margin-top: 24px;
  margin-bottom: 12px;
}

.templates-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.template-item {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px 16px;
}

.template-info {
  display: flex;
  gap: 12px;
  margin-bottom: 6px;
}

.template-type {
  font-weight: 600;
  font-size: 13px;
}

.template-id {
  font-size: 12px;
  color: var(--muted);
}

.template-content {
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

