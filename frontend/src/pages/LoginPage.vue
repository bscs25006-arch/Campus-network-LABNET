
<template>
  <div class="auth-container">
    <h1>Log in</h1>

    <form @submit.prevent="login">
      <div class="form-group">
        <label>Email</label>
        <input
          v-model="email"
          type="email"
          placeholder="Enter your email"
          required
        />
      </div>

      <div class="form-group">
        <label>Password</label>
        <input
          v-model="password"
          type="password"
          placeholder="Enter your password"
          required
        />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? "Logging in..." : "Log in" }}
      </button>

      <p v-if="message" class="success">{{ message }}</p>
      <p v-if="error" class="error">{{ error }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { api } from "../api";

const router = useRouter();

const email = ref("");
const password = ref("");
const message = ref("");
const error = ref("");
const loading = ref(false);

async function login() {
  message.value = "";
  error.value = "";
  loading.value = true;

  try {
    await api("/auth/login", "POST", {
      email: email.value,
      password: password.value,
    });

    message.value = "Login successful!";

    window.dispatchEvent(new Event("auth-changed"));

    await router.push("/labs");
  } catch (err) {
    error.value = err.message || "Login failed.";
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
