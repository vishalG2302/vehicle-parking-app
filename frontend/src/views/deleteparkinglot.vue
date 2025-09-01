
<template>
  <div class="container mt-4">
    <h2>Delete Parking Lot</h2>
    <p>Are you sure you want to delete this parking lot?</p>
    <form @submit.prevent="deleteParkingLot" class="mt-3">
      <div class="mb-3">
        <label class="form-label">Location name</label>
        <input class="form-control" v-model="loc_name"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">No spots</label>
        <input class="form-control" type="number" v-model="no_spots"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Address</label>
        <input class="form-control" v-model="address"  readonly/>
      </div>
      <div class="mb-3">
        <label class="form-label">Pincode</label>
        <input class="form-control" type="text" v-model="pincode"  readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Price per hour</label>
        <input class="form-control" type="number" step="0.01" v-model="price_per_hour"  readonly />
      </div>
      <button type="submit" class="btn btn-danger">Delete Parking Lot</button>
      <router-link to="/admindashboard" class="btn btn-outline-danger ms-2">Close</router-link>
    </form>
    <p class="text-success mt-2">{{ message }}</p>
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
      message: '',
      lotId: ''
    }
  },
  async mounted() {
    this.lotId = this.$route.params.lot_id

    try {
      const statusRes = await axios.get('/', { withCredentials: true })
      const status = statusRes.data.status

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

      // Fetch parking lot details
      const res = await axios.get(`/parkinglot/${this.lotId}`, { withCredentials: true })
      this.loc_name = res.data.loc_name
      this.address = res.data.address
      this.no_spots = res.data.no_spots
      this.pincode = res.data.pincode
      this.price_per_hour = res.data.price_per_hour

    } catch (err) {
      console.error('Error loading parking lot:', err)
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  },
  methods: {
    async deleteParkingLot() {
      try {
        await axios.post(`/deleteparkinglot/${this.lotId}`, {
          loc_name: this.loc_name,
          address: this.address,
          no_spots: this.no_spots,
          pincode: this.pincode,
          price_per_hour: this.price_per_hour
        }, { withCredentials: true })

        this.message = 'Parking lot updated successfully!'
        this.$router.push('/admindashboard') // Redirect after success

      } catch (err) {
        console.error('Error updating parking lot:', err)
        this.message = err.response?.data?.message || 'Failed to update parking lot.'
      }
    }
  }
}
</script>


<style>
.form-control {
  width: 50%;
}
</style>