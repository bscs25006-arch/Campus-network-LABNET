
<template>
  <div class="userbox">
    <template v-if="user">
      <span>{{ user.email }}</span>
      <span class="role">{{ user.role }}</span>

      <RouterLink to="/change-password">
        Change password
      </RouterLink>

      <RouterLink v-if="user.role === 'admin'" to="/admin">
        Admin
      </RouterLink>

      <button @click="logout">Log out</button>
    </template>

    <template v-else>
      <RouterLink to="/login">Log in</RouterLink>
      <RouterLink to="/register">Register</RouterLink>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { api } from "../api";

const router = useRouter();
const user = ref(null);

async function loadUser() {
  try {
    user.value = await api("/auth/me");
  } catch (err) {
    user.value = null;
  }
}

async function logout() {
  try {
    await api("/auth/logout", "POST");
    user.value = null;
    await router.push("/login");
  } catch (err) {
    console.error(err);
  }
}

onMounted(loadUser);
</script>

<style scoped>
.userbox {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.role {
  font-size: 12px;
  background: #e5e7eb;
  padding: 4px 8px;
  border-radius: 10px;
}

button {
  cursor: pointer;
  padding: 6px 10px;
}
</style>

