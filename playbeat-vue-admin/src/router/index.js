import { createRouter, createWebHashHistory } from 'vue-router'
import { isAuthed } from '../lib/auth.js'

import SalesOverview from '../pages/SalesOverview.vue'
import Payments from '../pages/Payments.vue'
import WhatsAppRail from '../pages/WhatsAppRail.vue'
import CrmLeads from '../pages/CrmLeads.vue'
import Invoices from '../pages/Invoices.vue'
import OutreachLogs from '../pages/OutreachLogs.vue'
import Login from '../pages/Login.vue'

// Hash history keeps the panel usable from a static file host / file:// with
// no server rewrite rules.
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/login', name: 'login', component: Login, meta: { bare: true } },
    { path: '/', name: 'overview', component: SalesOverview },
    { path: '/payments', name: 'payments', component: Payments },
    { path: '/rail', name: 'rail', component: WhatsAppRail },
    { path: '/crm', name: 'crm', component: CrmLeads },
    { path: '/invoices', name: 'invoices', component: Invoices },
    { path: '/outreach', name: 'outreach', component: OutreachLogs },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  const authed = isAuthed()
  if (!authed && to.name !== 'login') return { name: 'login' }
  if (authed && to.name === 'login') return { name: 'overview' }
  return true
})

export default router
