<!-- My bookings: the stored records for the logged-in student, newest first.
     An active booking can be cancelled. -->
<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'
import ErrorBox from '../components/ErrorBox.vue'
import StatusBadge from '../components/StatusBadge.vue'

const bookings = ref([])
const error = ref(null)
const loading = ref(true)
const message = ref('')

async function load() {
  try {
    bookings.value = await api('/bookings')
    error.value = null
  } catch (e) {
    error.value = e
  }
  loading.value = false
}

async function cancel(booking) {
  message.value = ''
  try {
    await api('/bookings/' + booking.id, 'DELETE')
    message.value = 'Booking for ' + booking.hostname + ' cancelled.'
    await load()
  } catch (e) {
    error.value = e
  }
}

function showTime(isoText) {
  return new Date(isoText).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

onMounted(load)
</script>

<template>
  <h1>My bookings</h1>
  <ErrorBox :error="error" />
  <p v-if="message" class="ok-box">{{ message }}</p>
  <p v-if="loading">Loading…</p>

  <p v-else-if="!error && bookings.length === 0" class="empty">
    You have no bookings yet. <RouterLink to="/book">Book a PC</RouterLink>
  </p>

  <table v-else-if="bookings.length > 0">
    <thead>
      <tr><th>PC</th><th>Purpose</th><th>Duration</th><th>From</th><th>Until</th><th>State</th><th></th></tr>
    </thead>
    <tbody>
      <tr v-for="booking in bookings" :key="booking.id">
        <td>{{ booking.hostname }}</td>
        <td>{{ booking.purpose }}</td>
        <td>{{ booking.duration_min }} min</td>
        <td>{{ showTime(booking.starts_at) }}</td>
        <td>{{ showTime(booking.ends_at) }}</td>
        <td><StatusBadge :status="booking.state" /></td>
        <td>
          <button v-if="booking.state === 'active'" class="small secondary" @click="cancel(booking)">Cancel</button>
        </td>
      </tr>
    </tbody>
  </table>
</template>
