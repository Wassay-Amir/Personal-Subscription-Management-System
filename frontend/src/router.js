import { createRouter, createWebHistory } from 'vue-router'
import { auth, isAdmin, loadUser } from './auth.js'
import SubscriptionsView from './views/SubscriptionsView.vue'
import SubscriptionFormView from './views/SubscriptionFormView.vue'
import AdminUsersView from './views/AdminUsersView.vue'
import StatusView from './views/StatusView.vue'
import LoginView from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'
import ChangePasswordView from './views/ChangePasswordView.vue'
import NotFoundView from './views/NotFoundView.vue'

// meta.auth  = only for logged-in users
// meta.admin = only for admins (the backend also checks: 403 for others)
// meta.guest = only for logged-out users (login, register)
const routes = [
  { path: '/', name: 'subscriptions', component: SubscriptionsView, meta: { auth: true } },
  { path: '/subscriptions/new', name: 'subscription-new', component: SubscriptionFormView, meta: { auth: true } },
  {
    path: '/subscriptions/:id(\\d+)/edit',
    name: 'subscription-edit',
    component: SubscriptionFormView,
    meta: { auth: true },
  },
  { path: '/admin/users', name: 'admin-users', component: AdminUsersView, meta: { auth: true, admin: true } },
  { path: '/status', name: 'status', component: StatusView, meta: { auth: true } },
  { path: '/change-password', name: 'change-password', component: ChangePasswordView, meta: { auth: true } },
  { path: '/login', name: 'login', component: LoginView, meta: { guest: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guest: true } },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView },
]

// Normal URLs like /login (no #). On the VM, Nginx's try_files sends them to index.html.
const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  if (!auth.checked) await loadUser()
  if (to.meta.auth && !auth.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.meta.admin && !isAdmin()) return { name: 'subscriptions' }
  if (to.meta.guest && auth.user) return { name: 'subscriptions' }
})

// Only allow redirects inside this app after login.
export function safeNext(next) {
  return typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') ? next : '/'
}

export default router
