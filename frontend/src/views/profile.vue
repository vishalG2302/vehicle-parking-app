<template>
  <div>
    <h2>Personal Information</h2>
    <form >
      <div class="mb-3">
        <label class="form-label">Email</label>
        <input class="form-control" v-model="email" readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Full name</label>
        <input class="form-control" v-model="fullname"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Address</label>
        <input class="form-control" v-model="address"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Pincode</label>
        <input class="form-control" v-model="pincode"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Phone</label>
        <input class="form-control" v-model="phone"  readonly />
      </div>
      <router-link to="/editprofile" class="btn btn-primary">Edit </router-link>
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
      fullname: '',
      address: '',
      pincode: '',
      phone: '',
      message: ''
    }
  },
  async mounted() {
    try {
      const res = await axios.get('/', { withCredentials: true })
      const status = res.data.status

      if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
      } else if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        this.$router.push('/admindashboard')
        return
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
        return
      }

      const res1 = await axios.get(`/userdata`, { withCredentials: true })
      this.email = res1.data.email
      this.fullname = res1.data.fullname
      this.address = res1.data.address
      this.pincode = res1.data.pincode
      this.phone = res1.data.phone

    } catch (err) {
      console.error('Error fetching user data:', err)
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  }
}
</script>

