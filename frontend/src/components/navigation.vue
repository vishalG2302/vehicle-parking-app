<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-light">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">Parking</router-link>

      <div class="collapse navbar-collapse">
        <ul class="navbar-nav me-auto">
          <template v-if="authStore.isLoggedIn">
            <template v-if="authStore.isAdmin">
              <li class="nav-item">
                <router-link class="nav-link" to="/adminreservations">Reservations</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/adminusers">Users</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/records">Records</router-link>
              </li>
              <li class="nav-item">
              <router-link class="nav-link" to="/adminsummary">Summary</router-link>
              </li>
              
            </template>
            <template v-else>
              <li class="nav-item">
                <router-link class="nav-link" to="/userrecords">Records</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/profile">Account</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/usersummary">Summary</router-link>
              </li>
            </template>
          </template>

          <template v-else>
            <li class="nav-item">
              <router-link class="nav-link" to="/login">Login</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/register">Register</router-link>
            </li>
          </template>
        </ul>

        <ul class="navbar-nav ms-auto">
          
              <a class="nav-link text-danger" href="#" @click="logout">Logout</a>
            
        </ul>
      </div>
    </div>
  </nav>
</template>

<script>
import axios from 'axios'
import { authStore } from '../store.js'

export default {
  setup() {
    return { authStore }
  },
  mounted() {
    this.checkStatus()
  },
  methods: {
    async checkStatus() {
      try {
        const res = await axios.get('/', { withCredentials: true })
        if (res.data.status === 'admin') {
          authStore.isLoggedIn = true
          authStore.isAdmin = true
        } else if (res.data.status === 'user') {
          authStore.isLoggedIn = true
          authStore.isAdmin = false
        } else {
          authStore.isLoggedIn = false
        }
      } catch {
        authStore.isLoggedIn = false
      }
    },
    async logout() {
      await axios.get('/logout', { withCredentials: true })
      authStore.isLoggedIn = false
      authStore.isAdmin = false
      this.$router.push('/login')
    }
  }
}
</script>
