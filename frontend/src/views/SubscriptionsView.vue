<script setup>
import { computed, onMounted, ref } from 'vue'
import {
  STATUSES,
  daysUntil,
  deleteSubscription,
  formatDate,
  listSubscriptions,
  money,
  monthlyCost,
  renewalText,
} from '../subscriptions.js'

const subs = ref([])
const loading = ref(true)
const error = ref('')
const filter = ref('all')
const confirmingId = ref(null) // which row shows "Delete? Yes / No"
const deletingId = ref(null)

async function load() {
  loading.value = true
  error.value = ''
  try {
    subs.value = await listSubscriptions()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
onMounted(load)

const active = computed(() => subs.value.filter((s) => s.status === 'active'))
const monthlyTotal = computed(() => active.value.reduce((sum, s) => sum + monthlyCost(s), 0))
const renewingSoon = computed(() =>
  active.value.filter((s) => {
    const d = daysUntil(s.renewal_date)
    return d >= 0 && d <= 7
  }),
)
const shown = computed(() => (filter.value === 'all' ? subs.value : subs.value.filter((s) => s.status === filter.value)))
const countOf = (status) => (status === 'all' ? subs.value.length : subs.value.filter((s) => s.status === status).length)

// Renewal hint is only meaningful for active subscriptions.
function renewalClass(sub) {
  if (sub.status !== 'active') return ''
  const d = daysUntil(sub.renewal_date)
  return d < 0 ? 'overdue' : d <= 7 ? 'soon' : ''
}

async function remove(sub) {
  deletingId.value = sub.id
  try {
    await deleteSubscription(sub.id)
    subs.value = subs.value.filter((s) => s.id !== sub.id)
  } catch (e) {
    error.value = e.message
  } finally {
    deletingId.value = null
    confirmingId.value = null
  }
}
</script>

<template>
  <div class="page-head">
    <h1>My subscriptions</h1>
    <RouterLink to="/subscriptions/new" class="button">+ Add subscription</RouterLink>
  </div>

  <section class="stats">
    <div class="stat">
      <span class="stat-label">Monthly spend</span>
      <span class="stat-value">{{ money(monthlyTotal) }}</span>
      <span class="stat-note">active subscriptions, per month</span>
    </div>
    <div class="stat">
      <span class="stat-label">Active</span>
      <span class="stat-value">{{ active.length }}</span>
      <span class="stat-note">of {{ subs.length }} in total</span>
    </div>
    <div class="stat">
      <span class="stat-label">Renewing this week</span>
      <span class="stat-value">{{ renewingSoon.length }}</span>
      <span class="stat-note">within the next 7 days</span>
    </div>
  </section>

  <p v-if="error" class="alert error">{{ error }}</p>

  <section class="card">
    <div class="tabs" role="tablist">
      <button
        v-for="f in ['all', ...STATUSES]"
        :key="f"
        class="tab"
        :class="{ on: filter === f }"
        role="tab"
        :aria-selected="filter === f"
        @click="filter = f"
      >
        {{ f }} <span class="count">{{ countOf(f) }}</span>
      </button>
    </div>

    <p v-if="loading" class="muted">Loading...</p>

    <div v-else-if="!subs.length" class="empty">
      <p>You have not added any subscriptions yet.</p>
      <RouterLink to="/subscriptions/new" class="button">Add your first subscription</RouterLink>
    </div>

    <p v-else-if="!shown.length" class="muted empty">No {{ filter }} subscriptions.</p>

    <ul v-else class="sub-list">
      <li v-for="s in shown" :key="s.id" class="sub">
        <div class="sub-main">
          <div class="sub-title">
            <strong>{{ s.name }}</strong>
            <span class="badge" :class="s.status">{{ s.status }}</span>
          </div>
          <div class="sub-meta">
            <span>{{ money(s.price) }} / {{ s.billing_cycle.replace('ly', '') }}</span>
            <span>Renewal {{ formatDate(s.renewal_date) }}</span>
            <span>{{ s.phone ?? 'phone unavailable' }}</span>
          </div>
          <div v-if="s.status === 'active'" class="renewal" :class="renewalClass(s)">
            {{ renewalText(daysUntil(s.renewal_date)) }}
          </div>
        </div>

        <div class="sub-actions">
          <template v-if="confirmingId === s.id">
            <span class="muted">Delete?</span>
            <button class="danger small" :disabled="deletingId === s.id" @click="remove(s)">
              {{ deletingId === s.id ? 'Deleting...' : 'Yes, delete' }}
            </button>
            <button class="ghost small" @click="confirmingId = null">No</button>
          </template>
          <template v-else>
            <RouterLink :to="`/subscriptions/${s.id}/edit`" class="button ghost small">Edit</RouterLink>
            <button class="ghost small" @click="confirmingId = s.id">Delete</button>
          </template>
        </div>
      </li>
    </ul>
  </section>
</template>
