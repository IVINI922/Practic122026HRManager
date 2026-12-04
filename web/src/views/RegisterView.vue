<template>
  <div class="app">
    <header class="topbar">
      <div class="brand">
        <div class="logo">HR AI</div>
      </div>
    </header>
    <div class="layout">
      <form @submit.prevent="handleRegister">
        <h1>Регистрация</h1>
        <p>Полное имя:</p>
        <input v-model="userName" placeholder="">
        <p>Логин:</p>
        <input v-model="userLogin" placeholder="">
        <p>Пароль:</p>
        <input v-model="userPsw" type="password" placeholder="">
        <div class="curr_vacancy_actions">
          <button type="submit">Зарегистрироваться</button>
          <button type="button" @click="router.push('/login')">Вход</button>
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
const userName = ref('')
const userLogin = ref('')
const userPsw = ref('')

const handleRegister = async () => {
  try {
    const res = await request.post('/auth/register', {
      email: userLogin.value,
      password: userPsw.value,
      full_name: userName.value
    })
    localStorage.setItem('user', JSON.stringify({ id: res.id, email: res.email, full_name: res.full_name }))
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
.logo {
  font-weight: 700;
  font-size: 16px;
  color: var(--primary);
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
  text-align: center;
}

</style>

