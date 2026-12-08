<script setup>
import { ref } from 'vue'
import { changePassword } from '../auth.js'
import { ApiError } from '../api.js'
import FormError from '../components/FormError.vue'

const oldPassword = ref('')
const newPassword = ref('')
const confirm = ref('')
const error = ref(null)
const done = ref(false)
const busy = ref(false)

async function submit() {
  error.value = null
  done.value = false
  if (newPassword.value !== confirm.value) {
    error.value = new ApiError('The new passwords do not match.', 400)
    return
  }
  busy.value = true
  try {
    await changePassword(oldPassword.value, newPassword.value)
    done.value = true
    oldPassword.value = newPassword.value = confirm.value = ''
  } catch (e) {
    error.value = e
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card narrow">
    <h1>Change password</h1>
    <p v-if="done" class="alert success">Your password has been changed.</p>
    <FormError :error="error" />

    <form @submit.prevent="submit">
      <label>
        Current password
        <input v-model="oldPassword" type="password" autocomplete="current-password" required />
      </label>
      <label>
        New password <span class="hint">at least 8 characters</span>
        <input v-model="newPassword" type="password" autocomplete="new-password" minlength="8" required />
      </label>
      <label>
        Confirm new password
        <input v-model="confirm" type="password" autocomplete="new-password" minlength="8" required />
      </label>
      <button type="submit" :disabled="busy">{{ busy ? 'Saving...' : 'Change password' }}</button>
    </form>
  </section>
</template>
