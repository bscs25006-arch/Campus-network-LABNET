
<template>
  <div class="userbox">
    <template v-if="user">
      <span class="email">{{ user.email }}</span>

      <span class="role">{{ user.role }}</span>

      <RouterLink to="/change-password">
        Change password
      </RouterLink>

      <RouterLink v-if="user.role === 'admin'" to="/admin">
        Admin
      </RouterLink>

      <button class="logout-btn" @click="logout">
        Log out
      </button>
    </template>

    <template v-else>
      <RouterLink to="/login">Log in</RouterLink>
      <RouterLink to="/register" class="register-btn">
        Register
      </RouterLink>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue";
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
    window.dispatchEvent(new Event("auth-changed"));
    await router.push("/login");
  } catch (err) {
    console.error(err);
  }
}

onMounted(() => {
  loadUser();
  window.addEventListener("auth-changed", loadUser);
});

onUnmounted(() => {
  window.removeEventListener("auth-changed", loadUser);
});
</script>

<style scoped>
.userbox {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  font-size: 14px;
}

.email {
  color: #ffffff;
  font-weight: 500;
}

.role {
  color: #bfdbfe;
  font-size: 12px;
  text-transform: capitalize;
  background: #1e3a5f;
  padding: 5px 10px;
  border-radius: 20px;
}

.userbox a {
  color: #ffffff;
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s;
}

.userbox a:hover {
  color: #93c5fd;
}

.logout-btn,
.register-btn {
  color: #ffffff;
  background: transparent;
  border: 1px solid #94a3b8;
  border-radius: 7px;
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  text-decoration: none;
}

.logout-btn:hover,
.register-btn:hover {
  background: #2563eb;
  border-color: #2563eb;
}
</style>
