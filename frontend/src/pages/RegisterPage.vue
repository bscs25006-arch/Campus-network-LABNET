
<template>
  <div class="auth-container">
    <h1>Register</h1>

    <form @submit.prevent="register">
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
          placeholder="Minimum 8 characters"
          minlength="8"
          required
        />
      </div>

      <div class="form-group">
        <label>Phone</label>
        <input
          v-model="phone"
          type="tel"
          placeholder="e.g. +923001234567"
          pattern="[+]?[0-9]{10,15}"
          required
        />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? "Registering..." : "Register" }}
      </button>

      <p v-if="message" class="success">{{ message }}</p>
      <p v-if="error" class="error">{{ error }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { api } from "../api";

const email = ref("");
const password = ref("");
const phone = ref("");
const message = ref("");
const error = ref("");
const loading = ref(false);

async function register() {
  message.value = "";
  error.value = "";
  loading.value = true;

  try {
   await api("/auth/register", "POST", {
  email: email.value,
  password: password.value,
  phone: phone.value,
});

    message.value = "Registration successful!";
    email.value = "";
    password.value = "";
    phone.value = "";
  } catch (err) {
    error.value = err.message || "Registration failed.";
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
