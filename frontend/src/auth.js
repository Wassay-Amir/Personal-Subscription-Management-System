// Who is logged in. The cookie is HttpOnly, so the only way to know is to ask
// the backend: GET /api/v1/auth/me returns { id, email, role } or 401.
import { reactive } from 'vue'
import { api } from './api.js'

export const auth = reactive({
  user: null, // { id, email, role } when logged in
  checked: false, // true once /auth/me has answered
})

export const isAdmin = () => auth.user?.role === 'admin'

export async function loadUser() {
  try {
    auth.user = await api('/auth/me')
  } catch {
    auth.user = null // 401 = not logged in; also covers "backend down"
  } finally {
    auth.checked = true
  }
}

export async function login(email, password) {
  auth.user = await api('/auth/login', { method: 'POST', body: { email, password } })
}

export async function register(email, password) {
  return api('/auth/register', { method: 'POST', body: { email, password } })
}

export async function logout() {
  try {
    await api('/auth/logout', { method: 'POST' })
  } finally {
    auth.user = null
  }
}

export async function changePassword(oldPassword, newPassword) {
  return api('/auth/change-password', {
    method: 'POST',
    body: { old_password: oldPassword, new_password: newPassword },
  })
}
