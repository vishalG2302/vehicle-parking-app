<template>
  <div>
    <h2 class="mt-4 mb-3">Current Reservations</h2>
    <p>{{ message }}</p>
    <div class="d-flex justify-content-end mb-3">
      <button class="btn btn-success" @click="exportToCSV">Export to CSV</button>
    </div>

    <div v-if="reservations.length > 0" class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Lot ID</th>
            <th>Spot ID</th>
            <th>User ID</th>
            <th>Vehicle No</th>
            <th>Start Time</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in reservations" :key="r.id">
            <td>{{ r.id }}</td>
            <td>{{ r.lot_id }}</td>
            <td>{{ r.spot_id }}</td>
            <td>{{ r.user_id }}</td>
            <td>{{ r.vehicle_no }}</td>
            <td>{{ formatTime(r.start_time) }}
              <span  class="text-warning" v-if="!r.is_parked">(booked time)</span>
              <span  class="text-danger" v-else>(parked time)</span>
            </td>
            <td>
              <p class="text-warning" v-if="!r.is_parked">booked</p>
              <p class="text-danger" v-else>parked</p>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>No bookings found.</p>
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
      selectedField: '',
      searchTerm: ''
    }
  },
  async mounted() {
    try {
      const res = await axios.get('/', { withCredentials: true })
      const status = res.data.status

      if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        await this.loadData()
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
    async loadData() {
      const res1 = await axios.get('/adminreservations', { withCredentials: true })
      this.reservations = res1.data.reservations
    },
    formatTime(timeStr) {
      const date = new Date(timeStr)
      return date.toLocaleString()
    },
    exportToCSV() {
      if (this.reservations.length === 0) {
        alert('No data to export.')
        return
      }

      const headers = [
        'ID', 'Lot ID', 'Spot ID', 'Vehicle No',
        'Start Time','Status'
      ]

      const csvRows = [
        headers.join(','),
        ...this.reservations.map(r =>
          [
            r.id, r.lot_id, r.spot_id, r.vehicle_no,
            this.formatTime(r.start_time) + (r.is_parked ? ' (parked time)' : ' (booked time)'),
            r.is_parked ? 'parked' : 'booked'
          ].map(value => `"${String(value).replace(/"/g, '""')}"`).join(',')
        )
      ]

      const csvContent = csvRows.join('\n')
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)

      const link = document.createElement('a')
      link.setAttribute('href', url)
      link.setAttribute('download', 'reservations.csv')
      link.click()

      URL.revokeObjectURL(url)
    }
  }
}
</script>
