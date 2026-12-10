<script setup>
import UserBox from './components/UserBox.vue'
</script>

<template>
  <header class="topbar">
    <div class="topbar-inner">
      <RouterLink to="/labs" class="brand">LabNet</RouterLink>
      <nav class="mainnav">
        <RouterLink to="/labs">Labs</RouterLink>
        <RouterLink to="/book">Book a PC</RouterLink>
        <RouterLink to="/bookings">My bookings</RouterLink>
      </nav>
      <!-- Noor: current user, role, login/logout and change password live in UserBox -->
      <UserBox />
    </div>
  </header>

  <main class="page">
    <RouterView />
  </main>
</template>
