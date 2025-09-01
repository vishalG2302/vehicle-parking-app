<template>
  <div>
    <h2 class="mt-3">Admin Dashboard</h2>
    <p class="lead">{{ message }}</p>

    <div class="mb-3">
      <router-link class="btn btn-primary" to="/addparkinglot">Add Parking Lot</router-link>
    </div>

    <div v-if="parkinglots.length > 0">
      <div v-for="lot in parkinglots" :key="lot.id" class="card mb-4 p-3">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <div class="">
            <h4>{{ lot.loc_name }} </h4>
            <p>Total Spots: {{ lot.parkingspots.length }} | Available Spots: {{ lot.parkingspots.filter(spot => !spot.is_occupied).length }} </p>
          </div>
          <div>
            <router-link :to="`/editparkinglot/${lot.id}`" class="btn btn-warning me-2">Edit</router-link>
            <router-link :to="`/deleteparkinglot/${lot.id}`" class="btn btn-danger">Delete</router-link>
          </div>
        </div>
        
        <div class="d-flex flex-wrap">
          <router-link
            v-for="spot in lot.parkingspots"
            :key="spot.id"
            :to="`/spotdetails/${spot.id}`"
            class="text-decoration-none"
          >
            <div
              :class="['spot-box', spot.is_occupied ? 'bg-danger' : 'bg-success']"
              class="text-white text-center m-1 p-2 rounded"
              style="width: 50px;"
            >
              {{ spot.is_occupied ? 'O' : 'A' }}
            </div>
          </router-link>
        </div>
      </div>
    </div>

    <p v-else>No parking lots available.</p>
  </div>
</template>

<script>
import axios from 'axios'
import { authStore } from '../store.js'

export default {
  data() {
    return {
      message: '',
      parkinglots: []
    }
  },
  async mounted() {
    try {
      const res = await axios.get('/', { withCredentials: true })
      const status = res.data.status

      if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        this.message = 'Welcome Admin'
        await this.loadParkingLots()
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
    async logout() {
      await axios.get('/logout', { withCredentials: true })
      authStore.isLoggedIn = false
      authStore.isAdmin = false
      this.$router.push('/login')
    },
    async loadParkingLots() {
      try {
        const res = await axios.get('/adminparkinglots', { withCredentials: true })
        this.parkinglots = res.data.parkinglots
      } catch (err) {
        console.error('Error loading parking lots:', err)
      }
    }
  }
}
</script>

<style>
.spot-box {
  cursor: pointer;
}
</style>
