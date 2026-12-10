
<template>
  <div class="auth-container">
    <h1>Change password</h1>

    <form @submit.prevent="changePassword">
      <div class="form-group">
        <label>Current password</label>
        <input
          v-model="currentPassword"
          type="password"
          required
        />
      </div>

      <div class="form-group">
        <label>New password</label>
        <input
          v-model="newPassword"
          type="password"
          minlength="8"
          required
        />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? "Updating..." : "Change password" }}
      </button>

      <p v-if="message" class="success">{{ message }}</p>
      <p v-if="error" class="error">{{ error }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { api } from "../api";

const currentPassword = ref("");
const newPassword = ref("");
const message = ref("");
const error = ref("");
const loading = ref(false);

async function changePassword() {
  message.value = "";
  error.value = "";
  loading.value = true;

  try {
    await api("/auth/change-password", "POST", {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    });

    message.value = "Password changed successfully!";
    currentPassword.value = "";
    newPassword.value = "";
  } catch (err) {
    error.value = err.message || "Password change failed.";
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.auth-container {
  max-width: 400px;
  margin: 40px auto;
  padding: 25px;
}

.form-group {
  margin-bottom: 15px;
}

label {
  display: block;
  margin-bottom: 6px;
}

input {
  width: 100%;
  padding: 10px;
  box-sizing: border-box;
}

button {
  padding: 10px 20px;
  cursor: pointer;
}

.success {
  color: green;
}

.error {
  color: red;
}
</style>
