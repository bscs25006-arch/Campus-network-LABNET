<!-- A coloured label for a PC status (free, busy, reserved, offline)
     or a booking state (active, used, expired, cancelled). -->
<script setup>
defineProps({ status: { type: String, required: true } })
</script>

<template>
  <span class="badge" :class="status">{{ status }}</span>
</template>
