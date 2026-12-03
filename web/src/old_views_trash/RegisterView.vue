<template>
  <div>
    <header-nav />
    <main class="main-container">
      <div class="container-btns">
        <div>
          <!-- <p id="pFeaturedItem">REGISTER</p> -->
        </div>
      </div>
      <div class="container-form">
        <form @submit="handleRegister">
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
          <input type="submit" value="Зарегистрироваться">
          <p>Есть аккаунт? <a href="/login">Авторизироваться</a></p>
          <p v-if="error" style="color:red;">{{ error }}</p>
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
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const { register, isLoading, error } = useAuth()
const router = useRouter()

const nameUser = ref('')
const surnameUser = ref('')
const patronymicUser = ref('')
const loginUser = ref('')
const passwordUser = ref('')

const handleRegister = async (e) => {
  e.preventDefault()
  await register({ name: nameUser.value, surname: surnameUser.value, patronimic: patronymicUser.value, login: loginUser.value, password: passwordUser.value })
  if (!error.value) router.push('/')
}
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
  /* width: 50%;
  margin: 0 auto; */
  display: flex;
  justify-content: center;
  align-items: center;
}
#pFeaturedItem {
  text-align: center
}
.container-form {
  width: 300px;
  margin: 0 auto;
  margin-bottom: 50px;
  display: block;
}
.container-form > form > p, a, button {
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
</style>
