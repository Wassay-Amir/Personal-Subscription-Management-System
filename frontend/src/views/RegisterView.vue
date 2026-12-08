<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '../auth.js'
import { ApiError } from '../api.js'
import FormError from '../components/FormError.vue'

const router = useRouter()

const email = ref('')
const password = ref('')
const confirm = ref('')
const error = ref(null)
const busy = ref(false)

async function submit() {
  error.value = null
  if (password.value !== confirm.value) {
    error.value = new ApiError('The two passwords do not match.', 400)
    return
  }
  busy.value = true
  try {
    const user = await register(email.value, password.value)
    // The email travels in history state, not the URL, so it never lands in server logs.
    router.push({ name: 'login', query: { registered: '1' }, state: { email: user.email } })
  } catch (e) {
    error.value = e
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card narrow">
    <h1>Create an account</h1>
    <FormError :error="error" />

    <form @submit.prevent="submit">
      <label>
        Email
        <input v-model.trim="email" type="email" autocomplete="email" required />
      </label>
      <label>
        Password <span class="hint">at least 8 characters</span>
        <input v-model="password" type="password" autocomplete="new-password" minlength="8" required />
      </label>
      <label>
        Confirm password
        <input v-model="confirm" type="password" autocomplete="new-password" minlength="8" required />
      </label>
      <button type="submit" :disabled="busy">{{ busy ? 'Creating...' : 'Register' }}</button>
    </form>

    <p class="muted">Already registered? <RouterLink to="/login">Log in</RouterLink></p>
  </section>
</template>
