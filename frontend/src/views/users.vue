<template>
    <div>
        <h2 class="mt-4 mb-3">Users</h2>
        <p>{{ message }}</p>
    
    <div class="d-flex mb-3 justify-content-between">
      <div class="d-flex  gap-1">
        <select v-model="selectedField" class="form-select w-auto">
          <option value="">Select Field</option>
          <option value="id">User ID</option>
          <option value="email">E-mail</option>
          <option value="fullname">Full Name</option>
          <option value="address">Address</option>
          <option value="pincode">Pincode</option>
          <option value="phone">Phone</option>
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
        <button class="btn btn-success" @click="exportToCSV">Export to CSV</button>
      </div>
    </div>
    

    <div v-if="users.length > 0" class="table-responsive">
      <table class="table table-bordered">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Email</th>
            <th>Full name</th>
            <th>Address</th>
            <th>Pincode</th>
            <th>Phone</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in filteredUsers" :key="u.id">
            <td>{{ u.id }}</td>
            <td>{{ u.email }}</td>
            <td>{{ u.fullname }}</td>
            <td>{{ u.address }}</td>
            <td>{{ u.pincode }}</td>
            <td>{{ u.phone }}</td>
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
      users: [],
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

  computed: {
    filteredUsers() {
      if (!this.selectedField || !this.searchTerm) {
        return this.users
      }

      const term = this.searchTerm.toLowerCase()

      return this.users.filter(r => {
        const value = String(r[this.selectedField]).toLowerCase()
        return value.includes(term)
      })
    }
  },


  methods: {
    async loadData() {
      const res1 = await axios.get('/adminusers', { withCredentials: true })
      this.users = res1.data.users
    },
    exportToCSV() {
      if (this.users.length === 0) {
        alert('No data to export.')
        return
      }

      const headers = [
        'ID', 'Email', 'Full Name', 'Address',
        'Pincode', 'Phone'
      ]

      const csvRows = [
        headers.join(','), // header row
        ...this.users.map(u =>
          [
            u.id, u.email, u.fullname, u.address,
            u.pincode, u.phone
          ].map(value => `"${String(value).replace(/"/g, '""')}"`).join(',')
        )
      ]

      const csvContent = csvRows.join('\n')
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)

      const link = document.createElement('a')
      link.setAttribute('href', url)
      link.setAttribute('download', 'users.csv')
      link.click()

      URL.revokeObjectURL(url)
    }
  }
}
</script>

