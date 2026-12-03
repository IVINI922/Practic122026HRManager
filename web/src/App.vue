<template>
  <router-view />
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { isLoggedIn } = useAuth()

const logout = () => {
  localStorage.removeItem('token')
  router.push('/login')
}
</script>
