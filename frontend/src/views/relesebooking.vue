  <template>
    <div class="container mt-4">
      <h2>Release the Parking Spot</h2>
      <form @submit.prevent="releasespot(reservation_id)" class="mt-3">

        <div class="mb-3">
          <label class="form-label">Reservation ID</label>
          <input type="text" class="form-control" v-model="reservation_id" readonly />
        </div>
        
        <div class="mb-3">
          <label class="form-label">Spot ID</label>
          <input type="text" class="form-control" v-model="spot_id" readonly />
        </div>

        <div class="mb-3">
          <label class="form-label">Lot ID</label>
          <input type="text" class="form-control" v-model="lot_id" readonly />
        </div>

        <div class="mb-3">
          <label class="form-label">User ID</label>
          <input type="number" class="form-control" v-model="user_id" readonly />
        </div>

        <div class="mb-3">
          <label class="form-label">Vehicle No</label>
          <input type="text" class="form-control" v-model="vehicle_no" readonly />
        </div>
        <div class="mb-3">
            <label class="form-label">Start Time</label>
            <input type="text" class="form-control" v-model="start_time" readonly>
        </div>
        <div class="mb-3">
            <label class="form-label">End Time</label>
            <input type="text" class="form-control"  v-model ="end_time" readonly>
        </div>
        <div class="mb-3">
            <label class="form-label">Duration</label>
            <input type="text" class="form-control" v-model ="duration_min " readonly>
        </div>
        <div class="rate">
            <label class="form-label">Rate per hour</label>
            <input type="text" class="form-control" v-model ="rate " readonly>
        </div>
        <div class="mb-3">
            <label class="form-label">Charges</label>
            <input type="text" class="form-control" v-model ="charges " readonly>
        </div>

        <div class="mt-3">
          <button type="submit" class="btn btn-danger btn-sm">Release</button>
          <router-link to="/userdashboard" class="btn btn-outline-danger ms-2">Close</router-link>
        </div>

        <p class="mt-3 text-success">{{ message }}</p>
      </form>
    </div>
  </template>

<script>
import axios from 'axios'
import { authStore } from '../store.js'
import { useRoute } from 'vue-router'

export default {
  data() {
    return {
      reservation_id: '',
      spot_id: '',
      lot_id: '',
      user_id: '',
      vehicle_no: '',
      start_time: '',
      end_time: '',
      duration_min: '',
      rate: '',
      charges: '',
      message: ''
    }
  },

  async mounted() {
    const route = useRoute()
    try {
      const statusRes = await axios.get('/', { withCredentials: true })
      const status = statusRes.data.status
      if (status === 'user') {
        authStore.isLoggedIn = true
        authStore.isAdmin = false
      } else if (status === 'admin') {
        authStore.isLoggedIn = true
        authStore.isAdmin = true
        this.$router.push('/admindashboard')
      } else {
        authStore.isLoggedIn = false
        this.$router.push('/login')
      }

      const reservation_id = route.params.reservation_id

      const res = await axios.get(`/releasebooking/${reservation_id}`, { withCredentials: true })
      this.reservation_id = res.data.reservation_id
      this.lot_id = res.data.lot_id
      this.spot_id = res.data.spot_id
      this.user_id = res.data.user_id
      this.vehicle_no = res.data.vehicle_no
      this.start_time = new Date(res.data.start_time).toLocaleString()
      this.end_time = new Date(res.data.end_time).toLocaleString()
      this.duration_min = res.data.duration_min.toFixed(2)
      this.rate = res.data.rate.toFixed(2)
      this.charges = res.data.charges.toFixed(2)
    } catch {
      authStore.isLoggedIn = false
      this.$router.push('/login')
    }
  },

  methods: {
    async releasespot() {
      try {
        const res1 = await axios.post(`/releasebooking/${this.reservation_id}`, {
          spot_id: this.spot_id,
          lot_id: this.lot_id,
          user_id: this.user_id,
          vehicle_no: this.vehicle_no,
          start_time: this.start_time,
          end_time: this.end_time,
          duration_min: this.duration_min,
          rate: this.rate,
          charges: this.charges
        }, { withCredentials: true })

        this.message = res1.data.message
        this.$router.push('/userdashboard') // Redirect to user dashboard
      } catch (err) {
        console.error('Error releasing spot:', err)
        this.message = 'Failed to release the parking spot.'
      }
    }
  }
}
</script>