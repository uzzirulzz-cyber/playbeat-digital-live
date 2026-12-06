import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import TwIcon from './components/TwIcon.vue'
import './styles/app.css'

const app = createApp(App)
// Base icon is registered globally: leaf components (TwButton, TwAlert,
// TwModal, sidebar items) all render <tw-icon> without re-importing it.
app.component('TwIcon', TwIcon)
app.use(router).mount('#app')
