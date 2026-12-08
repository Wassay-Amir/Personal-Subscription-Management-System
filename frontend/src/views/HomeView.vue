<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api.js'
import { auth } from '../auth.js'

// /health and /whoami show which server answered and how we reached it.
// Useful to check the app end to end: laptop (Vite) or VM1 (Nginx -> VM2).
const health = ref(null)
const whoami = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    ;[health.value, whoami.value] = await Promise.all([api('/health'), api('/whoami')])
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <section class="card">
    <h1>Welcome, {{ auth.user.email }}</h1>
    <p class="muted">
      You are logged in as <span class="badge" :class="auth.user.role">{{ auth.user.role }}</span>.
    </p>
  </section>

  <section class="card">
    <h2>Connection</h2>
    <p v-if="error" class="alert error">{{ error }}</p>
    <dl v-else-if="health && whoami" class="facts">
      <dt>API server</dt>
      <dd>{{ health.hostname }} ({{ health.ip }})</dd>
      <dt>Database</dt>
      <dd>
        <span class="badge" :class="health.database ? 'ok' : 'down'">
          {{ health.database ? 'connected' : 'not reachable' }}
        </span>
      </dd>
      <dt>Request came from</dt>
      <dd>{{ whoami.client_ip }} ({{ whoami.type }})</dd>
      <dt>Your real IP (X-Real-IP)</dt>
      <dd>{{ whoami.x_real_ip || 'not set (no proxy in between)' }}</dd>
    </dl>
    <p v-else class="muted">Loading...</p>
  </section>
</template>
