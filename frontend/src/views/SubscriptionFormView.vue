<script setup>
// One form for both "add" (/subscriptions/new) and "edit" (/subscriptions/:id/edit).
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import FormError from '../components/FormError.vue'
import {
  CYCLES,
  STATUSES,
  createSubscription,
  getSubscription,
  todayIso,
  updateSubscription,
} from '../subscriptions.js'

const route = useRoute()
const router = useRouter()
const id = route.params.id
const editing = computed(() => Boolean(id))

const form = reactive({
  name: '',
  price: '',
  billing_cycle: 'monthly',
  renewal_date: todayIso(),
  status: 'active',
  phone: '',
})
const error = ref(null)
const loading = ref(Boolean(id))
const notFound = ref(false)
const busy = ref(false)

onMounted(async () => {
  if (!id) return
  try {
    const sub = await getSubscription(id)
    Object.assign(form, { ...sub, price: String(sub.price), phone: sub.phone ?? '' })
  } catch (e) {
    if (e.status === 404) notFound.value = true
    else error.value = e
  } finally {
    loading.value = false
  }
})

async function submit() {
  error.value = null
  busy.value = true
  const data = { ...form, price: Number(form.price) }
  delete data.id
  try {
    if (editing.value) await updateSubscription(id, data)
    else await createSubscription(data)
    router.push({ name: 'subscriptions' })
  } catch (e) {
    error.value = e
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card form-card">
    <h1>{{ editing ? 'Edit subscription' : 'Add a subscription' }}</h1>

    <p v-if="loading" class="muted">Loading...</p>
    <div v-else-if="notFound">
      <p class="alert error">This subscription does not exist.</p>
      <RouterLink to="/">Back to my subscriptions</RouterLink>
    </div>

    <template v-else>
      <FormError :error="error" />
      <form @submit.prevent="submit">
        <label>
          Name
          <input v-model="form.name" maxlength="100" placeholder="Netflix" required />
        </label>

        <div class="row">
          <label>
            Price
            <input v-model="form.price" type="number" min="0" step="0.01" placeholder="9.99" required />
          </label>
          <label>
            Billing cycle
            <select v-model="form.billing_cycle">
              <option v-for="c in CYCLES" :key="c" :value="c">{{ c }}</option>
            </select>
          </label>
        </div>

        <div class="row">
          <label>
            Next renewal
            <input v-model="form.renewal_date" type="date" required />
          </label>
          <label>
            Status
            <select v-model="form.status">
              <option v-for="s in STATUSES" :key="s" :value="s">{{ s }}</option>
            </select>
          </label>
        </div>

        <label>
          Contact phone <span class="hint">stored encrypted, e.g. +923001234567</span>
          <input
            v-model.trim="form.phone"
            type="tel"
            pattern="\+?\d{7,15}"
            title="7 to 15 digits, may start with +"
            placeholder="+923001234567"
            required
          />
        </label>

        <div class="form-actions">
          <RouterLink to="/" class="button ghost">Cancel</RouterLink>
          <button type="submit" :disabled="busy">
            {{ busy ? 'Saving...' : editing ? 'Save changes' : 'Add subscription' }}
          </button>
        </div>
      </form>
    </template>
  </section>
</template>
