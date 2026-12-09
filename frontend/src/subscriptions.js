// Subscriptions are called "records" in the API (/api/v1/records).
import { api } from './api.js'

export const listSubscriptions = () => api('/records')
export const getSubscription = (id) => api(`/records/${id}`)
export const createSubscription = (data) => api('/records', { method: 'POST', body: data })
export const updateSubscription = (id, data) => api(`/records/${id}`, { method: 'PUT', body: data })
export const deleteSubscription = (id) => api(`/records/${id}`, { method: 'DELETE' })

export const CYCLES = ['weekly', 'monthly', 'yearly']
export const STATUSES = ['active', 'cancelled', 'expired']

// What one subscription costs per month, whatever its billing cycle.
export function monthlyCost(sub) {
  if (sub.billing_cycle === 'weekly') return (sub.price * 52) / 12
  if (sub.billing_cycle === 'yearly') return sub.price / 12
  return sub.price
}

export const money = (n) =>
  Number(n).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })

// "2026-12-30" -> whole days from today (negative = in the past). Uses local dates, no time zones.
export function daysUntil(isoDate) {
  const [y, m, d] = isoDate.split('-').map(Number)
  const today = new Date()
  const start = new Date(today.getFullYear(), today.getMonth(), today.getDate())
  return Math.round((new Date(y, m - 1, d) - start) / 86_400_000)
}

export function renewalText(days) {
  if (days === 0) return 'Renews today'
  if (days === 1) return 'Renews tomorrow'
  if (days > 1) return `Renews in ${days} days`
  if (days === -1) return 'Renewal was yesterday'
  return `Renewal was ${-days} days ago`
}

export function formatDate(isoDate) {
  const [y, m, d] = isoDate.split('-').map(Number)
  return new Date(y, m - 1, d).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
}

// Today's date as "YYYY-MM-DD" (local), for the date picker default.
export function todayIso() {
  const t = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}`
}
