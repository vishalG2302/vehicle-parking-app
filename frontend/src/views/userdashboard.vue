<template>
  <div>
    <h2 class="mt-4 mb-3">User Dashboard</h2>
    <p class="lead">{{ message }}</p>

    <h4 class="mt-5">Bookings</h4>
    <div v-if="reservations.length > 0" class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Lot ID</th>
            <th>Spot ID</th>
            <th>Vehicle No</th>
            <th>Start Time</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in reservations" :key="r.id">
            <td>{{ r.id }}</td>
            <td>{{ r.lot_id }}</td>
            <td>{{ r.spot_id }}</td>
            <td>{{ r.vehicle_no }}</td>
            <td>
              <span>{{ formatTime(r.start_time) }}</span>
              <span v-if="!r.is_parked" class="text-warning ms-2">(booked time)</span>
              <span v-else class="text-danger ms-2">(parked time)</span>
            </td>
            <td>
              <button v-if="!r.is_parked" class="btn btn-warning btn-sm" @click="parkOut(r.id)">Park Out</button>
              <router-link v-else class="btn btn-danger btn-sm" :to="`/relesebooking/${r.id}`">Release</router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>No bookings found.</p>

    <h4 class="mt-5">Available Parking Lots</h4>

    <div class="d-flex mb-3 gap-2">
      <select v-model="selectedField" class="form-select w-auto">
        <option value="">Select Field</option>
        <option value="loc_name">Location</option>
        <option value="address">Address</option>
      </select>

      <input 
        type="text" 
        class="form-control w-25"
        v-model="searchTerm" 
        :placeholder="selectedField ? 'Enter value' : 'Select field first'"
        :disabled="!selectedField"
      />
    </div>


    <div class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Location Name</th>
            <th>Address</th>
            <th>Rate (per hour)</th>
            <th>Availability</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="lot in filteredParkingLots" :key="lot.id">
            <td>{{ lot.id }}</td>
            <td>{{ lot.loc_name }}</td>
            <td>{{ lot.address }}</td>
            <td>Rs.{{ lot.price_per_hour }}</td>
            <td>{{ lot.parkingspots.filter(spot => !spot.is_occupied).length }}</td>
            <td>
                <router-link 
                  v-if="lot.parkingspots.find(spot => !spot.is_occupied)" 
                  :to="`/bookingspot/${lot.id}/${lot.parkingspots.find(spot => !spot.is_occupied).id}`" 
                  class="btn btn-success btn-sm">
                  Book
                </router-link>
                <span v-else class="text-muted">Full</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { authStore } from '../store.js'

export default {
  data() {
    return {
      message: '',
      reservations: [],
      parkingLots: [],
      searchTerm: '',
      selectedField: ''
    }
  },
  async mounted() {
    try {
      const res = await axios.get('/', { withCredentials: true })
      const status = res.data.status

      if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
        this.message = 'Welcome User'
        await this.loadData()
      } else if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        this.$router.push('/admindashboard')
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
      }
    } catch {
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  },

  computed: {
    filteredParkingLots() {
      if (!this.selectedField || !this.searchTerm) {
        return this.parkingLots
      }

      const term = this.searchTerm.toLowerCase()

      return this.parkingLots.filter(r => {
        const value = String(r[this.selectedField]).toLowerCase()
        return value.includes(term)
      })
    }
  },
  

  methods: {
    async loadData() {
      const res1 = await axios.get('/userreservations', { withCredentials: true })
      const res2 = await axios.get('/userparkinglots', { withCredentials: true })
      this.reservations = res1.data.reservations
      this.parkingLots = res2.data.parkinglots
    },
    formatTime(timeStr) {
      const date = new Date(timeStr)
      return date.toLocaleString()
    },
    async parkOut(reservationId) {
      await axios.post(`/parkout/${reservationId}`, {}, { withCredentials: true })
      await this.loadData()
    }
  }
}
</script>
