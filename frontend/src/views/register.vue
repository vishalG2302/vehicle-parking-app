<template>
  <div>
    <h2>Register</h2>
    <form @submit.prevent="register">
      <div class="mb-3">
        <label class="form-label">Email</label>
        <input class="form-control" v-model="email"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">Password</label>
        <input class="form-control" v-model="password" type="password"  required />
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
        <input class="form-control" v-model="phone" required />
      </div>
      <button class="btn btn-primary" type="submit">Register</button>
    </form>
    <p>{{ message }}</p>
  </div>
</template>

<script>
import axios from 'axios'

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
  methods: {
    async register() {
      try {
        const res = await axios.post('/register', {
          email: this.email,
          password: this.password,
          fullname: this.fullname,
          address: this.address,
          pincode: this.pincode,
          phone: this.phone
        }, { withCredentials: true })
        this.message = res.data.message
        this.$router.push('/login')
      } catch (err) {
        this.message = err.response.data.message
      }
    }
  }
}
</script>