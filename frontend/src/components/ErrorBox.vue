<!-- Shows an API error. A 401 means "not logged in", so it links to the login page. -->
<script setup>
defineProps({ error: { type: Object, default: null } })
</script>

<template>
  <div v-if="error" class="error-box">
    <template v-if="error.status === 401">
      Please <RouterLink to="/login">log in</RouterLink> first.
    </template>
    <template v-else>{{ error.message }}</template>
  </div>
</template>
