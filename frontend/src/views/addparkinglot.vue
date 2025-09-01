<template>
  <div class="container1 mt-4" >
    <h2>Add Parking Lot</h2>
    <form @submit.prevent="addParkingLot" class="mt-3">
      <div class="mb-3">
        <label class="form-label">Location name</label>
        <input class="form-control" v-model="loc_name"  required />
      </div>
      <div class="mb-3">
        <label class="form-label">No spots</label>
        <input class="form-control" v-model="no_spots"  required />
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
        <label class="form-label">Price per hour</label>
        <input class="form-control" v-model="price_per_hour"  required />
      </div>
      <button type="submit" class="btn btn-primary">Add Parking Lot</button>
      <router-link to="/admindashboard" class="btn btn-outline-danger ms-2">Close</router-link>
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
      loc_name: '',
      address: '',
      no_spots: '',
      pincode: '',
      price_per_hour: '',
      message: ''
    }
  },
  async mounted() {
    try {
      const res = await axios.get('/', { withCredentials: true })
      const status = res.data.status

      if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
      } else if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
        this.$router.push('/userdashboard')
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
      }
    } catch {
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  },
  methods: {
    async addParkingLot() {
      try {
        const res = await axios.post('/addparkinglot', {
          loc_name: this.loc_name,
          address: this.address,
          no_spots: this.no_spots,
          pincode: this.pincode,
          price_per_hour: this.price_per_hour
        }, { withCredentials: true })

        this.message = res.data.message
        this.$router.push('/admindashboard') // Redirect to admin dashboard
      } catch (err) {
        this.message = err.response.data.message
      }
    }
  }
}
</script>

<style>
.container1 {
  max-width: 600px;
}

.form-control {
  width: 50%;
}
</style>
