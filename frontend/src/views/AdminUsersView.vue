<script setup>
// Admin-only page. The router hides it from normal users and the backend
// answers 403 anyway, so a normal user can never read this list.
import { onMounted, ref } from 'vue'
import { api } from '../api.js'

const users = ref([])
const error = ref('')
const loading = ref(true)

onMounted(async () => {
  try {
    users.value = await api('/admin/users')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="card">
    <h1>All users</h1>
    <p v-if="error" class="alert error">{{ error }}</p>
    <p v-else-if="loading" class="muted">Loading...</p>
    <table v-else class="table">
      <thead>
        <tr><th>ID</th><th>Email</th><th>Role</th></tr>
      </thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td>
          <td>{{ u.email }}</td>
          <td><span class="badge" :class="u.role">{{ u.role }}</span></td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
