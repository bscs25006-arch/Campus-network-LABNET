<!-- One lab: every PC with its live status. A free PC has a "Book" link. -->
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api.js'
import ErrorBox from '../components/ErrorBox.vue'
import StatusBadge from '../components/StatusBadge.vue'

const route = useRoute()
const lab = ref(null)
const pcs = ref([])
const error = ref(null)
const loading = ref(true)
let timer = null

async function load() {
  try {
    const data = await api('/labs/' + route.params.id + '/pcs')
    lab.value = data.lab
    pcs.value = data.pcs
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
  <p><RouterLink to="/labs">← All labs</RouterLink></p>
  <ErrorBox :error="error" />
  <p v-if="loading">Loading…</p>

  <template v-if="lab">
    <h1>{{ lab.name }}</h1>
    <p class="muted" v-if="lab.subnet">
      Subnet {{ lab.subnet }} · gateway {{ lab.gateway }} · PCs {{ lab.pc_range }}
    </p>

    <p v-if="pcs.length === 0" class="empty">No PCs have checked in from this lab yet.</p>

    <table v-else>
      <thead>
        <tr><th>PC</th><th>Status</th><th></th></tr>
      </thead>
      <tbody>
        <tr v-for="pc in pcs" :key="pc.id">
          <td>{{ pc.hostname }}</td>
          <td><StatusBadge :status="pc.status" /></td>
          <td>
            <RouterLink v-if="pc.status === 'free'" class="button small"
                        :to="{ path: '/book', query: { lab: lab.id, pc: pc.id } }">Book</RouterLink>
          </td>
        </tr>
      </tbody>
    </table>
  </template>
</template>
