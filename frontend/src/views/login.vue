<template>
  <div>
    <h2>Login</h2>
    <form @submit.prevent="login">
      <div class="mb-3">
        <label class="form-label">Email</label>
        <input class="form-control" v-model="email"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">Password</label>
        <input class="form-control" v-model="password" type="password"  required />
      </div>
      <button class="btn btn-primary" type="submit"> Login </button>
    </form>
    <p>{{ message }}</p>
  </div>
</template>

<script>
import axios from 'axios'
import { authStore } from '../store.js'

export default {
  data() {
    return {
      email: '',
      password: '',
      message: ''
    }
  },
  methods: {
    async login() {
      try {
        const res = await axios.post('/login', {
          email: this.email,
          password: this.password
        }, { withCredentials: true })  // <- this is important for sessions/cookies

        if (res.data.status === 'admin') {
          authStore.isLoggedIn = true
          authStore.isAdmin = true
          this.$router.push('/admindashboard')
        } else if (res.data.status === 'user') {
          authStore.isLoggedIn = true
          authStore.isAdmin = false
          this.$router.push('/userdashboard')
        }
      } catch (err) {
        this.message = err.response.data.message
      }
    }
  }
}
</script>
