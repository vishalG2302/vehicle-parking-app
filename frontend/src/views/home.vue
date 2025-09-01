<template>
  <div v-if="!loading">
    <h1>this is "/"</h1>
  </div>

</template>

<script setup>
import axios from 'axios'
import { useRouter } from 'vue-router'
import { onMounted, ref } from 'vue'

const router = useRouter()
const loading = ref(true)



onMounted(async () => {
  try {
    const response = await axios.get('/')

    // Check if user is unauthenticated
    if (response.data.status === 'unauthenticated') {
      router.push('/login')
      return  // stop further execution
    }

    // Now check the user's status
    const status = response.data.status

    if (status === 'admin') {
      router.push('/admindashboard')
    } else if (status === 'user') {
      router.push('/userdashboard')
    } else {
      // In case some unexpected status comes
      console.error('Unexpected user status:', status)
    }
  } 

  catch (error) {
    if (error.response && error.response.status === 401) {
      router.push('/login')  // Not logged in
    } else {
      console.error('Unexpected error:', error)
    }
  } 

  finally {
    loading.value = false
  }
})
</script>


