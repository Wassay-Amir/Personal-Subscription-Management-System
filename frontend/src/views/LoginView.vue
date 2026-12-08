<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login } from '../auth.js'
import { safeNext } from '../router.js'
import FormError from '../components/FormError.vue'

const route = useRoute()
const router = useRouter()

const email = ref(history.state?.email || '') // filled in after registering
const password = ref('')
const error = ref(null)
const busy = ref(false)

async function submit() {
  error.value = null
  busy.value = true
  try {
    await login(email.value, password.value)
    router.push(safeNext(route.query.next))
  } catch (e) {
    error.value = e
    password.value = ''
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card narrow">
    <h1>Log in</h1>
    <p v-if="route.query.registered && !error" class="alert success">Account created. You can log in now.</p>
    <p v-if="route.query.expired && !error" class="alert info">Your session has expired. Please log in again.</p>
    <FormError :error="error" />

    <form @submit.prevent="submit">
      <label>
        Email
        <input v-model.trim="email" type="email" autocomplete="email" required />
      </label>
      <label>
        Password
        <input v-model="password" type="password" autocomplete="current-password" required />
      </label>
      <button type="submit" :disabled="busy">{{ busy ? 'Logging in...' : 'Log in' }}</button>
    </form>

    <p class="muted">No account yet? <RouterLink to="/register">Register</RouterLink></p>
  </section>
</template>
