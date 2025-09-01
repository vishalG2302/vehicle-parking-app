<template>
  <div class="charts">
    <div class="barchart">
      <h5>Location wise Parking</h5>
      <Bar v-if="barData.labels.length" :data="barData" :options="barOptions" />
      <p v-else>No data available</p>
    </div>

    <div class="barchart">
      <h5>Location wise Spending</h5>
      <Bar v-if="spendingData.labels.length" :data="spendingData" :options="spendingOptions" />
      <p v-else>No data available</p>
    </div>
    
  </div>
</template>

<script>
import { Bar } from 'vue-chartjs'
import { Chart as ChartJS, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'
import axios from 'axios'
import { authStore } from '../store'

ChartJS.register(BarElement, CategoryScale, LinearScale, Tooltip, Legend)

export default {
  components: { Bar },
  data() {
    return {
      barData: {
        labels: [],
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



      spendingData: {
      labels: [],
      datasets: [{
        label: 'Total Spending (₹)',
        data: [],
        backgroundColor: 'rgba(153, 102, 255, 0.5)'
      }]
      },
      spendingOptions: {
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

      if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
      } else if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        this.$router.push('/admindashboard')
        return
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
        return
      }

      const res = await axios.get('/usersummery', { withCredentials: true })
      this.barData.labels = res.data.loc_names
      this.barData.datasets[0].data = res.data.location_frequency
      this.spendingData.labels = res.data.loc_names
      this.spendingData.datasets[0].data = res.data.loc_wise_spend
      
      
    } catch (err) {
      console.error('Error fetching user data:', err)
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
.charts {
  display: flex;
  justify-content: center;
  margin-top: 50px;
}
</style>
