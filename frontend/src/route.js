import { createRouter, createWebHistory } from 'vue-router'
import Register from './views/register.vue'
import Login from './views/login.vue'
import Home from './views/home.vue'
import Userdashboard from './views/userdashboard.vue'
import Admindashboard from './views/admindashboard.vue'

import addparkinglot from './views/addparkinglot.vue'
import deleteparkinglot from './views/deleteparkinglot.vue'
import editparkinglot from './views/editparkinglot.vue'
import spotdetails from './views/spotdetails.vue'
import adminusers from './views/users.vue'

import Bookingspot from './views/bookingspot.vue'
import Relesebooking from './views/relesebooking.vue'
import userrecords from './views/userrecords.vue'
import profile from './views/profile.vue'
import editprofile from './views/editprofile.vue'

import reservation from './views/reservation.vue'
import records from './views/records.vue'

import usersummery from './views/usersummery.vue'
import adminsummery from './views/adminsummery.vue'



const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/register', name: 'register', component: Register },
    { path: '/login', name: 'login', component: Login },
    { path: '/userdashboard', name: 'userdashboard', component: Userdashboard },
    { path: '/admindashboard', name: 'admindashboard', component: Admindashboard },
    { path: '/', name: 'home', component: Home },

    { path: '/addparkinglot', name: 'addparkinglot', component: addparkinglot },
    { path: '/deleteparkinglot/:lot_id', name: 'deleteparkinglot', component: deleteparkinglot },
    { path: '/editparkinglot/:lot_id', name: 'editparkinglot', component: editparkinglot },
    { path: '/spotdetails/:spot_id', name: 'spotdetails', component: spotdetails },
    { path: '/adminusers', name: 'adminusers', component: adminusers },

    { path: '/bookingspot/:lot_id/:spot_id', name: 'bookingspot', component: Bookingspot },
    { path: '/relesebooking/:reservation_id', name: 'relesebooking', component: Relesebooking },
    { path: '/userrecords', name: 'userrecords', component: userrecords },
    { path: '/profile', name: 'profile', component: profile },
    { path: '/editprofile', name: 'editprofile', component: editprofile },

    { path: '/records', name: 'records', component: records },
    { path: '/adminreservations', name: 'adminreservations', component: reservation },

    { path: '/usersummary', name: 'usersummary', component: usersummery },
    { path: '/adminsummary', name: 'adminsummary', component: adminsummery },

  ]
})

export default router
