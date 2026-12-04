import { ref, computed } from 'vue'
import request from '@/utils/request'
import { useRouter } from 'vue-router'

export function useAuth() {
  const router = useRouter()
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const isLoading = ref(false)
  const error = ref(null)
  const isLoggedIn = computed(() => !!token.value)

  const loadUser = async () => {
    const saved = localStorage.getItem('user')
    if (saved) {
      try {
        user.value = JSON.parse(saved)
      } catch {
        user.value = null
      }
    }
  }

  const login = async (credentials) => {
    isLoading.value = true
    error.value = null
    try {
      const res = await request.post('/auth/login', {
        email: credentials.email,
        password: credentials.password
      }, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      })
      token.value = res.accessToken
      user.value = { id: res.iduser, login: res.login }
      localStorage.setItem('token', res.accessToken)
      localStorage.setItem('user', JSON.stringify(user.value))
      router.push('/')
    } catch (e) {
      error.value = e.response?.data || 'Ошибка входа'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  const register = async (credentials) => {
    isLoading.value = true
    error.value = null
    try {
      const res = await request.post('/auth/register', {
        email: credentials.email,
        password: credentials.password,
        full_name: credentials.full_name
      })
      token.value = res.accessToken
      user.value = { id: res.user.Iduser, login: res.user.Login }
      localStorage.setItem('token', res.accessToken)
      localStorage.setItem('user', JSON.stringify(user.value))
      router.push('/')
    } catch (e) {
      error.value = e.response?.data || 'Ошибка регистрации'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/')
  }

  loadUser()
  return { user, token, isLoading, error, isLoggedIn, login, register, logout }
}
