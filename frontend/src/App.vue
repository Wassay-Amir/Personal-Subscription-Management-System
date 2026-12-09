<script setup>
import { useRouter } from 'vue-router'
import { auth, isAdmin, logout } from './auth.js'

const router = useRouter()

async function onLogout() {
  try {
    await logout()
  } finally {
    router.push({ name: 'login' })
  }
}
</script>

<template>
  <header class="topbar">
    <RouterLink to="/" class="brand">Subscription Manager</RouterLink>

    <nav v-if="auth.user" class="nav">
      <RouterLink to="/">Subscriptions</RouterLink>
      <RouterLink v-if="isAdmin()" to="/admin/users">Users</RouterLink>
      <RouterLink to="/status">Status</RouterLink>
      <RouterLink to="/change-password">Change password</RouterLink>
      <span class="who">
        {{ auth.user.email }}
        <span class="badge" :class="auth.user.role">{{ auth.user.role }}</span>
      </span>
      <button class="link-button" @click="onLogout">Log out</button>
    </nav>
    <nav v-else-if="auth.checked" class="nav">
      <RouterLink to="/login">Log in</RouterLink>
      <RouterLink to="/register">Register</RouterLink>
    </nav>
  </header>

  <main class="page">
    <RouterView />
  </main>
</template>
