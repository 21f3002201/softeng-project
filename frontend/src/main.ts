import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.css'
import { clearSession, restoreSession } from './services/auth'
import { setUnauthorizedHandler } from './lib/http'

setUnauthorizedHandler(() => {
  clearSession()
  if (router.currentRoute.value.path !== '/login') {
    router.push('/login')
  }
})

async function bootstrap() {
  await restoreSession()

  createApp(App)
    .use(router)
    .mount('#app')
}

bootstrap()