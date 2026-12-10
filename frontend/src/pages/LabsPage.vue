<!-- All labs, with how many PCs are free / busy / reserved / offline in each.
     Refreshes every 15 seconds so the counts stay live. -->
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { api } from '../api.js'
import ErrorBox from '../components/ErrorBox.vue'

const labs = ref([])
const error = ref(null)
const loading = ref(true)
let timer = null

async function load() {
  try {
    labs.value = await api('/labs')
    error.value = null
  } catch (e) {
    error.value = e
  }
  loading.value = false
}

onMounted(function () {
  load()
  timer = setInterval(load, 15000)
})

onUnmounted(function () {
  clearInterval(timer)
})
</script>

<template>
  <h1>Labs</h1>
  <p class="hint">PC status updates every 15 seconds.</p>

  <ErrorBox :error="error" />
  <p v-if="loading">Loading…</p>
  <p v-else-if="!error && labs.length === 0" class="empty">
    No labs yet. An admin needs to add labs and run the subnet planner.
  </p>

  <div class="cards">
    <RouterLink v-for="lab in labs" :key="lab.id" :to="'/labs/' + lab.id" class="card">
      <h2>{{ lab.name }}</h2>
      <p class="muted">{{ lab.subnet ? lab.subnet : 'Subnet not planned yet' }}</p>
      <div class="counts">
        <span class="badge free">{{ lab.pcs.free }} free</span>
        <span class="badge busy">{{ lab.pcs.busy }} busy</span>
        <span class="badge reserved">{{ lab.pcs.reserved }} reserved</span>
        <span class="badge offline">{{ lab.pcs.offline }} offline</span>
      </div>
    </RouterLink>
  </div>
</template>
