  <template>
    <div class="container mt-4">
      <h2>Book the Parking Spot</h2>
      <form @submit.prevent="bookSpot" class="mt-3">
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
          <input
            type="text"
            class="form-control"
            v-model="vehicle_no"
            required
            pattern="^[A-Z]{2}\s\d{2}\s[A-Z]{2}\s\d{4}$"
            placeholder="MH 12 AB 1234"
          />
          <small class="text-muted">Format: MH 12 AB 1234</small>
        </div>

        <div class="mt-3">
          <button type="submit" class="btn btn-primary">Book Parking Spot</button>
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
        spot_id: '',
        lot_id: '',
        user_id: '',
        vehicle_no: '',
        message: ''
      }
    },

    async mounted() {
      const route = useRoute()
      try {
        const res = await axios.get('/', { withCredentials: true })
        const status = res.data.status
        this.lot_id = route.params.lot_id
        this.spot_id = route.params.spot_id
        this.user_id = res.data.user_id 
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
      } catch {
        authStore.isLoggedIn = false
        this.$router.push('/login')
      }
    },

    methods: {
      async bookSpot() {
        try {
          const res = await axios.post('/bookingspot', {
          spot_id: this.spot_id,
          lot_id: this.lot_id,
          vehicle_no: this.vehicle_no  
          }, { withCredentials: true })

          this.message = res.data.message
          this.$router.push('/userdashboard') 
        } catch (err) {
          console.error(err.response)
          this.message = err.response?.data?.message || 'Booking failed.'
        }
      }
    }
  }
  </script>

  <style scoped>
  .container {
    max-width: 500px;
  }
  </style>
