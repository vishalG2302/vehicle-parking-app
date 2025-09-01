<template>
  <div class="charts">
    <div class="barchart">
      <h5>Parking Spot Summary</h5>
      <p>Occupied: {{ occupied_spots }}</p>
      <p>Available: {{ unoccupied_spots }}</p>
      <Bar v-if="barData.labels.length" :data="barData" :options="barOptions" />
      <p v-else>No data available</p>
    </div>
    <div class="linechart">
      <h5>Revenue Trend</h5>
      <Line v-if="trendData.labels.length" :data="trendData" :options="trendOptions" />
      <p v-else>No data available</p>
    </div>
    <div class="barchart">
      <h5>Location wise Revenue</h5>
      <Bar v-if="revenueData.labels.length" :data="revenueData" :options="revenueOptions" />
      <p v-else>No data available</p>
    </div>
  </div>
</template>

<script>
import { Bar, Line } from 'vue-chartjs'
import {Chart as ChartJS,BarElement,LineElement,PointElement,CategoryScale,LinearScale,Tooltip,Legend} from 'chart.js'
import axios from 'axios'
import { authStore } from '../store'

ChartJS.register(BarElement,LineElement,PointElement,CategoryScale,LinearScale,Tooltip,Legend)

export default {
  components: { Bar, Line },
  data() {
    return {
      occupied_spots: 0,
      unoccupied_spots: 0,
      barData: {
        labels: ['Occupied', 'Available'],
        datasets: [{
          label: 'Parkings',
          data: [],
          backgroundColor: 'rgba(75,192,192,0.5)'
        }]
      },
      barOptions: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            ticks: { stepSize: 1 }
          }
        }
      },
      trendData: {
        labels: [],
        datasets: [{
          label: 'Revenue (₹)',
          data: [],
          borderColor: 'rgba(153, 102, 255, 1)',
          backgroundColor: 'rgba(153, 102, 255, 0.2)',
          fill: true,
          tension: 0.4
        }]
      },
      trendOptions: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true
          }
        }
      },
      
      
      revenueData: {
      labels: [],
      datasets: [{
        label: 'Total revenue (₹)',
        data: [],
        backgroundColor: 'rgba(153, 102, 255, 0.5)'
      }]
      },
      revenueOptions: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true
          }
        }
      }
    }
  },
  async mounted() {
    try {
      const res1 = await axios.get('/', { withCredentials: true })
      const status = res1.data.status

      if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
      } else if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
        this.$router.push('/userdashboard')
        return
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
        return
      }

      const res = await axios.get('/adminsummery', { withCredentials: true })

      this.occupied_spots = res.data.occupied_spots
      this.unoccupied_spots = res.data.unoccupied_spots
      this.revenueData.labels = res.data.loc_names
      this.revenueData.datasets[0].data = res.data.loc_wise_revenue


      


      this.barData = {
        labels: ['Occupied', 'Available'],
        datasets: [{
          label: 'Parkings',
          data: [this.occupied_spots, this.unoccupied_spots],
          backgroundColor: 'rgba(75,192,192,0.5)'
        }]
      }

      this.trendData.labels = (res.data.revenue_dates || []).map(dateStr => {
        const dateObj = new Date(dateStr)
        
        return dateObj.toLocaleDateString('en-US', { weekday: 'short', day: 'numeric' })
      })
      this.trendData.datasets[0].data = res.data.revenue_values || []

    } catch (err) {
      console.error('Error fetching admin data:', err)
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  }
}
</script>

<style>
.barchart {
  width: 50%;
  background: rgb(204, 225, 243);
  border-radius: 25px;
  padding: 25px;
  margin: 30px ;
}
.linechart {
  width: 50%;
  background: rgb(204, 225, 243);
  border-radius: 25px;
  padding: 25px;
  margin: 30px ;
}

.charts {
  display: flex;
  justify-content: center;
  margin-top: 50px;
}
</style>
