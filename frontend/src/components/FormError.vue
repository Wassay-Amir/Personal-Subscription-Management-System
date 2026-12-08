<script setup>
// Shows an ApiError: the message plus any field problems the backend listed.
defineProps({ error: { type: Object, default: null } })
</script>

<template>
  <div v-if="error" class="alert error" role="alert">
    <strong>{{ error.message }}</strong>
    <ul v-if="error.details?.length">
      <li v-for="d in error.details" :key="d">{{ d }}</li>
    </ul>
  </div>
</template>
