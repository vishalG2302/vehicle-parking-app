<template>
  <div>
    <h2>Account</h2>
    <form @submit.prevent="edituser">
      <div class="mb-3">
        <label class="form-label">Email</label>
        <input class="form-control" v-model="email" required />
      </div>
      <div class="mb-3">
        <label class="form-label">Password</label>
        <input class="form-control" v-model="password" type="password" required />
      </div>
      <div class="mb-3">
        <label class="form-label">Full name</label>
        <input class="form-control" v-model="fullname"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">Address</label>
        <input class="form-control" v-model="address"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">Pincode</label>
        <input class="form-control" v-model="pincode"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">Phone</label>
        <input class="form-control" v-model="phone"  required />
      </div>
      <button class="btn btn-primary" type="submit">Update</button>
      <router-link to="/profile" class="btn btn-outline-danger ms-2" >Cancel</router-link>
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
      this.password = res1.data.password
      this.fullname = res1.data.fullname
      this.address = res1.data.address
      this.pincode = res1.data.pincode
      this.phone = res1.data.phone

    } catch (err) {
      console.error('Error fetching user data:', err)
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  },

  methods: {
    async edituser() {
      try {
        await axios.post(`/edituserdata`, {
          email: this.email,
          password: this.password,
          fullname: this.fullname,
          address: this.address,
          pincode: this.pincode,
          phone: this.phone
        }, { withCredentials: true })

        this.message = 'User information updated successfully!'
        this.$router.push('/userdashboard')

      } catch (err) {
        console.error('Error updating user data:', err)
        this.message = err.response?.data?.message || 'Failed to update.'
      }
    }
  }
}
</script>

