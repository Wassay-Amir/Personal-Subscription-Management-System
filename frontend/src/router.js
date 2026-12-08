import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from './auth.js'
import HomeView from './views/HomeView.vue'
import LoginView from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'
import ChangePasswordView from './views/ChangePasswordView.vue'
import NotFoundView from './views/NotFoundView.vue'

// meta.auth  = only for logged-in users
// meta.guest = only for logged-out users (login, register)
const routes = [
  { path: '/', name: 'home', component: HomeView, meta: { auth: true } },
  { path: '/login', name: 'login', component: LoginView, meta: { guest: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guest: true } },
  { path: '/change-password', name: 'change-password', component: ChangePasswordView, meta: { auth: true } },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView },
]

// Normal URLs like /login (no #). On the VM, Nginx's try_files sends them to index.html.
const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  if (!auth.checked) await loadUser()
  if (to.meta.auth && !auth.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.meta.guest && auth.user) return { name: 'home' }
})

// Only allow redirects inside this app after login.
export function safeNext(next) {
  return typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') ? next : '/'
}

export default router
