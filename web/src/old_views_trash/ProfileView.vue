<template>
  <div>
    <header-nav />
    <main class="main-container">
      <div class="container-btns">
        <div>
          <!-- <p id="pFeaturedItem">PROFILE</p> -->
        </div>
      </div>
      <div class="container-form">
        <form @submit="handleUpdate">
          <p>Имя</p>
          <input v-model="nameUser" type="text" name="nameUser"><br>
          <p>Фамилия</p>
          <input v-model="surnameUser" type="text" name="surnameUser"><br>
          <p>Отчество</p>
          <input v-model="patronymicUser" type="text" name="patronymicUser"><br>
          <p>Логин</p>
          <input v-model="loginUser" type="text" name="loginUser"><br>
          <p>Пароль</p>
          <input v-model="passwordUser" type="password" name="passwordUser"><br><br>
          <input type="submit" value="Сохранить">
          <p v-if="error" style="color:red;">{{ error }}</p>
          <button id="btnLeave" @click="logoutAcc">Выйти</button>
        </form>
      </div>
    </main>
    <footer>
      <div>
        <div><img src="../images/about_copenothing.png" alt=""></div>
        <div><img src="../images/footer_right.png" alt=""></div>
      </div>
      <div id="footerBottom">
        <a href="">COPYRIGHT 2023 COPENOTHING. ALL RIGHTS RESERVED</a>
        <a href="">TERMS OF SERVICE</a>
        <a href="">PRIVACY POLICY</a>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import HeaderNav from '@/components/HeaderNav.vue'
import { useAuth } from '@/composables/useAuth'
import request from '@/utils/request'

const { user, token, logout, error } = useAuth()
const router = useRouter()

const nameUser = ref('')
const surnameUser = ref('')
const patronymicUser = ref('')
const loginUser = ref('')
const passwordUser = ref('')

const loadProfile = async () => {
  if (!user.value) {
    router.push('/login')
    return
  }
  try {
    const u = await request.get('/user/' + user.value.id)
    nameUser.value = u.name
    surnameUser.value = u.surname
    patronymicUser.value = u.patronimic
    passwordUser.value = u.password
    loginUser.value = u.login
  } catch {
    router.push('/login')
  }
}

const handleUpdate = async (e) => {
  e.preventDefault()
  try {
    await request.put('/user/' + user.value.id, {
      surname: surnameUser.value,
      name: nameUser.value,
      patronimic: patronymicUser.value,
      status: 'active',
      role: 'client',
      login: loginUser.value,
      password: passwordUser.value
    })
    user.value = { id: user.value.id, login: loginUser.value }
    localStorage.setItem('user', JSON.stringify(user.value))
    alert('Сохранено')
  } catch (e) {
    error.value = e.response?.data || 'Ошибка сохранения'
    alert('Ошибка')
  }
}

const logoutAcc = async (e) => {
  e.preventDefault()
  logout()
  router.push("/")
}

onMounted(loadProfile)
</script>

<style scoped>
*:not(a) {
  color: black
}
.main-container {
  background-color: #87E464;
  padding: 0;
  margin: 0;
}
.container-btns {
  margin-top: 12px;
  display: flex;
  justify-content: space-between;
}
.container-form {
  width: 300px;
  margin: 0 auto;
  margin-bottom: 50px;
  display: block;
}
.container-form > form >  p, a, button {
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
  font-size: 17px;
}
.container-form > form > input {
  border: none;
  border-radius: 10px;
  height: 25px;
  font-size: 17px;
  font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
}
a {
  text-decoration: none;
  margin-left: 10px;
}
footer {
  border-radius: 25px;
  background-color: white;
  padding: 10px;
}
footer > div {
  display: flex;
}
#footerBottom {
  display: block;
}
#footerBottom > a {
  margin-inline: 20px;
}


#btnLeave {
  background-color: black;
  display: block;
  color: red;
  border: solid 1px;
  border-color: red;
  border-radius: 12px;
  margin-top: 10px;
}
</style>
