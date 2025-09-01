<template>
  <div>
    <h2 class="mt-4 mb-3">Records</h2>
    <p>{{ message }}</p>

    
    <div class="d-flex mb-3 justify-content-between">
      <div>
          <button class="btn btn-success" @click="exportToCSV">Export to CSV</button>
      </div>
    </div>

    
    <div class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>User_ID</th>
            <th>Lot_ID</th>
            <th>Spot_ID</th>
            <th>Vehicle_No</th>
            <th>Start_Time</th>
            <th>End_Time</th>
            <th>Duration</th>
            <th>Charges</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in records " :key="r.id">
            <td>{{ r.id }}</td>
            <td>{{ r.user_id }}</td>
            <td>{{ r.lot_id }}</td>
            <td>{{ r.spot_id }}</td>
            <td>{{ r.vehicle_no }}</td>
            <td>{{ formatTime(r.start_time) }}</td>
            <td>{{ formatTime(r.end_time) }}</td>
            <td>{{ Number(r.duration).toFixed(2) }}</td>
            <td>{{ r.charges }}</td>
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
      records: [],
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
        await this.loadRecords()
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

  

  methods: {
    async loadRecords() {
      try {
        const res = await axios.get('/userrecords', { withCredentials: true })
        this.records = res.data
      } catch (error) {
        console.error('Error loading records:', error)
      }
    },
    formatTime(timeStr) {
      const date = new Date(timeStr)
      return date.toLocaleString()
    },
    exportToCSV() {
      if (this.records.length === 0) {
        alert('No data to export.')
        return
      }

      const headers = [
        'ID', 'Lot_ID', 'Spot_ID', 'User_ID',
        'Vehicle_No', 'Start_Time', 'End_Time',
        'Duration', 'Charges'
      ]

      const csvRows = [
        headers.join(','), // header row
        ...this.records.map(r =>
          [
            r.id, r.lot_id, r.spot_id, r.user_id,
            r.vehicle_no, r.start_time, r.end_time,
            r.duration, r.charges
          ].map(value => `"${String(value).replace(/"/g, '""')}"`).join(',')
        )
      ]

      const csvContent = csvRows.join('\n')
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)

      const link = document.createElement('a')
      link.setAttribute('href', url)
      link.setAttribute('download', 'records.csv')
      link.click()

      URL.revokeObjectURL(url)
    }
  }
}
</script>

