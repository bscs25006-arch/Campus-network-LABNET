import { createRouter, createWebHistory } from 'vue-router'

// Noor: account pages
import RegisterPage from '../pages/RegisterPage.vue'
import LoginPage from '../pages/LoginPage.vue'
import ChangePasswordPage from '../pages/ChangePasswordPage.vue'

// Aisha: LabNet pages
import LabsPage from '../pages/LabsPage.vue'
import LabPage from '../pages/LabPage.vue'
import BookPage from '../pages/BookPage.vue'
import BookingsPage from '../pages/BookingsPage.vue'
import NotFoundPage from '../pages/NotFoundPage.vue'

const routes = [
  { path: '/', redirect: '/labs' },

  // Noor
  { path: '/register', component: RegisterPage },
  { path: '/login', component: LoginPage },
  { path: '/change-password', component: ChangePasswordPage },

  // Aisha
  { path: '/labs', component: LabsPage },
  { path: '/labs/:id', component: LabPage },
  { path: '/book', component: BookPage },
  { path: '/bookings', component: BookingsPage },

  { path: '/:pathMatch(.*)*', component: NotFoundPage },
]

// createWebHistory gives normal URLs like /labs/2. On VM1, Nginx's
// "try_files $uri /index.html" makes a page refresh on such a URL work.
export default createRouter({
  history: createWebHistory(),
  routes: routes,
})
