import { reactive } from 'vue'

export const authStore = reactive({
  isLoggedIn: false,
  isAdmin: false
})
