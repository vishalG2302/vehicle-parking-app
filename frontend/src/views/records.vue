<template>
  <div>
    <h2 class="mt-4 mb-3">Records</h2>
    <p>{{ message }}</p>

    <div class="d-flex mb-3 justify-content-between">
      <div class="d-flex  gap-1">
        <select v-model="selectedField" class="form-select w-auto">
          <option value="">Select Field</option>
          <option value="user_id">User ID</option>
          <option value="lot_id">Lot ID</option>
          <option value="spot_id">Spot ID</option>
          <option value="vehicle_no">Vehicle No</option>
        </select>

        <input 
          type="text" 
          class="form-control w-100 gap-1"
          v-model="searchTerm" 
          :placeholder="selectedField ? 'Enter value' : 'Select field first'"
          :disabled="!selectedField"
        />
      </div>
      <div>
        <button class="btn btn-warning m-1" @click="triggerExportCSV">Export & Email CSV</button>
        <button class="btn btn-success m-1" @click="exportToCSV">Download CSV</button>
      </div>
    </div>

    
    <div class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Lot_ID</th>
            <th>Spot_ID</th>
            <th>User_ID</th>
            <th>Vehicle_No</th>
            <th>Start_Time</th>
            <th>End_Time</th>
            <th>Duration</th>
            <th>Charges</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in filteredRecords" :key="r.id">
            <td>{{ r.id }}</td>
            <td>{{ r.lot_id }}</td>
            <td>{{ r.spot_id }}</td>
            <td>{{ r.user_id }}</td>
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

      if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        await this.loadRecords()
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

  computed: {
    filteredRecords() {
      if (!this.selectedField || !this.searchTerm) {
        return this.records
      }

      const term = this.searchTerm.toLowerCase()

      return this.records.filter(r => {
        const value = String(r[this.selectedField]).toLowerCase()
        return value.includes(term)
      })
    }
  },

  methods: {
    async loadRecords() {
      try {
        const res = await axios.get('/adminrecords', { withCredentials: true })
        this.records = res.data
      } catch (error) {
        console.error('Error loading records:', error)
      }
    },
    formatTime(timeStr) {
      const date = new Date(timeStr)
      return date.toLocaleString()
    },
    async triggerExportCSV() {
      try {
        const response = await axios.post('/export-csv', {}, { withCredentials: true })
        this.message = response.data.message
      } catch (error) {
        console.error('Error triggering CSV export:', error)
        this.message = 'Failed to initiate export. Please try again.'
      }
    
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

