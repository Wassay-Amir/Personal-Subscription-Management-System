import { createApp } from 'vue'
import App from './App.vue'
import router from './router.js'
import { auth } from './auth.js'
import { setSessionExpiredHandler } from './api.js'
import './style.css'

// A protected request answered 401: the 30-minute login has run out.
setSessionExpiredHandler(() => {
  if (!auth.user) return
  auth.user = null
  router.push({ name: 'login', query: { expired: '1', next: router.currentRoute.value.fullPath } })
})

createApp(App).use(router).mount('#app')
