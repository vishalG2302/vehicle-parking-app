<template>
  <div class="container mt-4">
    <h2>Parking Spot Details</h2>
    <form class="mt-3">
      <div class="mb-3">
        <label class="form-label">Lot ID</label>
        <input class="form-control" v-model="lot_id" readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Spot ID</label>
        <input class="form-control" v-model="spot_id" readonly />
      </div>
      <div class="mb-3">
        <label class="form-label">Is Occupied</label>
        <input class="form-control" v-model="is_occupied_display" readonly />
      </div>

      <div v-if="is_occupied" class="mb-3">
        <label class="form-label">User ID</label>
        <input class="form-control" v-model="user_id" readonly />
      </div>
      <div v-if="is_occupied" class="mb-3">
        <label class="form-label">Vehicle No</label>
        <input class="form-control" v-model="vehicle_no" readonly />
      </div>

      <div class="mt-2">
        <button v-if="!is_occupied" @click.prevent="deleteSpot" class="btn btn-danger">Delete</button>
        <router-link to="/admindashboard" class="btn btn-outline-danger ms-2">Close</router-link>
      </div>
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
      lot_id: '',
      spot_id: '',
      is_occupied: false,
      user_id: '',
      vehicle_no: '',
      message: ''
    }
  },
  computed: {
    is_occupied_display() {
      return this.is_occupied ? 'Occupied' : 'Available'
    }
  },
  async mounted() {
    this.spot_id = this.$route.params.spot_id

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

      // Fetch parking spot details
      const res = await axios.get(`/parkingspot/${this.spot_id}`, { withCredentials: true })

      this.lot_id = res.data.lot_id
      this.spot_id = res.data.spot_id
      this.is_occupied = res.data.is_occupied
      this.user_id = res.data.user_id || ''
      this.vehicle_no = res.data.vehicle_no || ''

    } catch (err) {
      console.error('Error loading parking spot details:', err)
      this.$router.push('/login')
    }
  },
  methods: {
    async deleteSpot() {
      try {
        await axios.post(`/deletespot/${this.spot_id}`, { withCredentials: true })
        this.message = 'Parking spot deleted successfully!'
        this.$router.push('/admindashboard')
      } catch (err) {
        console.error('Error deleting spot:', err)
        this.message = 'Failed to delete spot.'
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
