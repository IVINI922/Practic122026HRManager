import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import LettersTemplatesView from '@/views/LettersTemplatesView.vue'
import RedactVacancyView from '@/views/RedactVacancyView.vue'
import CreateVacancyView from '@/views/CreateVacancyView.vue'
import CreateCandidateView from '@/views/CreateCandidateView.vue'
import RedactCandidateView from '@/views/RedactCandidateView.vue'
import ProfileView from '@/views/ProfileView.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfileView
  },
  {
    path: '/templates',
    name: 'templates',
    component: LettersTemplatesView
  },
  {
    path: '/redact_vacancy',
    name: 'redact_vacancy',
    component: RedactVacancyView
  },
  {
    path: '/create_vacancy',
    name: 'create_vacancy',
    component: CreateVacancyView
  },
  {
    path: '/create_candidate',
    name: 'create_candidate',
    component: CreateCandidateView
  },
  {
    path: '/redact_candidate',
    name: 'redact_candidate',
    component: RedactCandidateView
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from) => {
  const { isLoggedIn, token } = useAuth()

  if(!isLoggedIn.value) {
    if(to.name == 'login' || to.name === 'register') {
      return true
    }

    return '/login'
  }
  return true
})

export default router
