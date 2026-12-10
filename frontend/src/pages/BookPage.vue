<!-- The booking form (4 fields): lab, PC, duration and purpose.
     Only free PCs are offered. On success it goes to "My bookings". -->
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import ErrorBox from '../components/ErrorBox.vue'

const route = useRoute()
const router = useRouter()

const labs = ref([])
const freePcs = ref([])
const labId = ref('')
const pcId = ref('')
const duration = ref(15)
const purpose = ref('')

const error = ref(null)
const formError = ref('')
const saving = ref(false)

async function loadLabs() {
  try {
    labs.value = await api('/labs')
    error.value = null
  } catch (e) {
    error.value = e
  }
}

// When a lab is chosen, load its PCs and keep only the free ones.
async function loadFreePcs() {
  freePcs.value = []
  pcId.value = ''
  if (labId.value === '') {
    return
  }
  try {
    const data = await api('/labs/' + labId.value + '/pcs')
    for (const pc of data.pcs) {
      if (pc.status === 'free') {
        freePcs.value.push(pc)
      }
    }
  } catch (e) {
    error.value = e
  }
}

async function submit() {
  formError.value = ''
  if (pcId.value === '') {
    formError.value = 'Choose a free PC.'
    return
  }
  if (purpose.value.trim().length < 3) {
    formError.value = 'Write a purpose of at least 3 characters.'
    return
  }

  saving.value = true
  try {
    await api('/bookings', 'POST', {
      pc_id: Number(pcId.value),
      duration_min: Number(duration.value),
      purpose: purpose.value.trim(),
    })
    router.push('/bookings')
  } catch (e) {
    if (e.status === 401) {
      error.value = e
    } else {
      formError.value = e.message
    }
  }
  saving.value = false
}

onMounted(async function () {
  await loadLabs()
  // Coming from a lab page's "Book" link: pre-select that lab and PC.
  if (route.query.lab) {
    labId.value = String(route.query.lab)
    await loadFreePcs()
    if (route.query.pc) {
      pcId.value = String(route.query.pc)
    }
  }
})
</script>

<template>
  <h1>Book a PC</h1>
  <p class="hint">A booking holds the PC for you. It ends when you log in on that PC, cancel it, or the time runs out.</p>

  <ErrorBox :error="error" />

  <form class="form" @submit.prevent="submit">
    <label>
      Lab
      <select v-model="labId" @change="loadFreePcs" required>
        <option value="" disabled>Choose a lab</option>
        <option v-for="lab in labs" :key="lab.id" :value="String(lab.id)">
          {{ lab.name }} ({{ lab.pcs.free }} free)
        </option>
      </select>
    </label>

    <label>
      PC
      <select v-model="pcId" :disabled="freePcs.length === 0" required>
        <option value="" disabled>
          {{ labId === '' ? 'Choose a lab first' : (freePcs.length === 0 ? 'No free PCs in this lab' : 'Choose a free PC') }}
        </option>
        <option v-for="pc in freePcs" :key="pc.id" :value="String(pc.id)">{{ pc.hostname }}</option>
      </select>
    </label>

    <label>
      Duration
      <select v-model="duration">
        <option :value="15">15 minutes</option>
        <option :value="30">30 minutes</option>
        <option :value="60">60 minutes</option>
      </select>
    </label>

    <label>
      Purpose
      <input v-model="purpose" type="text" maxlength="200" placeholder="e.g. DCN lab assignment" required @input="formError = ''" />
    </label>

    <p v-if="formError" class="error-box">{{ formError }}</p>

    <button type="submit" :disabled="saving">{{ saving ? 'Booking…' : 'Book this PC' }}</button>
  </form>
</template>
