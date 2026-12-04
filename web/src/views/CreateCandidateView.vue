<template>
  <div class="app">
    <header class="topbar">
      <button @click="router.push('/')">Назад</button>
    </header>
    <div class="layout">
      <form @submit.prevent="handleCreate">
        <h1>Добавление кандидата</h1>
        <p>Имя:</p>
        <input v-model="candidateName" placeholder="">
        <p>Email:</p>
        <input v-model="candidateEmail" placeholder="">
        <p>Телефон:</p>
        <input v-model="candidatePhone" placeholder="">
        <p>Резюме:</p>
        <textarea v-model="candidateResume" rows="10"></textarea>
        <div class="curr_vacancy_actions">
          <button type="submit">Добавить</button>
        </div>
      </form>
    </div>
  </div>
</template>



<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const candidateName = ref('')
const candidateEmail = ref('')
const candidatePhone = ref('')
const candidateResume = ref('')

const handleCreate = async () => {
  try {
    await request.post('/candidates/', {
      name: candidateName.value,
      email: candidateEmail.value,
      phone: candidatePhone.value,
      resume_text: candidateResume.value
    }, {
      headers: { 'Authorization': 'Bearer ' + localStorage.getItem('token') }
    })
    router.push('/')
  } catch (e) {
    alert('Не удалось')
  }
}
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

</style>

