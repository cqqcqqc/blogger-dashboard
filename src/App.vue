<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { load, ready, error, offline, today, busy } from './store'
import { dateKey } from './metrics'

import Accounts from './Accounts.vue'
import Assistant from './Assistant.vue'
import CalendarView from './CalendarView.vue'
import Checklist from './Checklist.vue'
import Dashboard from './Dashboard.vue'
import Deals from './Deals.vue'
import Ideas from './Ideas.vue'
import Reports from './Reports.vue'
import Rewrite from './Rewrite.vue'
import Rivals from './Rivals.vue'
import Settings from './Settings.vue'
import WordCheck from './WordCheck.vue'

load()
const clock = setInterval(() => (today.value = dateKey()), 30000)
onUnmounted(() => clearInterval(clock))

const pages = {
  dash: { label: '📊 总览看板', component: Dashboard },
  accounts: { label: '👤 账号管理', component: Accounts },
  assistant: { label: '🤖 智能运营助手', component: Assistant },
  rival: { label: '📡 竞品监控', component: Rivals },
  cal: { label: '📅 内容日历排期', component: CalendarView },
  ideas: { label: '💡 选题灵感库', component: Ideas },
  rewrite: { label: '✍️ 跨平台一键改写', component: Rewrite },
  checklist: { label: '✅ 今日发布清单', component: Checklist },
  data: { label: '💰 数据 & 收益', component: Reports },
  deals: { label: '📑 商单管理', component: Deals },
  banned: { label: '🛡️ 违禁词检测', component: WordCheck },
  settings: { label: '⚙️ 设置 / AI', component: Settings },
} as const
const active = ref<keyof typeof pages>('dash')
function navigate(key: keyof typeof pages) {
  active.value = key
  window.scrollTo({ top: 0 })
}
</script>
<template>
  <div class="layout">
    <!-- ============ SIDEBAR ============ -->
    <aside class="side">
      <div class="logo">博主运营中台<small>多平台自媒体 · 盈利增长</small></div>
      <nav class="nav">
        <button
          v-for="(item, key) in pages"
          :key="key"
          :data-page="key"
          :class="{ active: key === active }"
          :aria-current="key === active ? 'page' : undefined"
          @click="navigate(key)"
        >
          {{ item.label }}
        </button>
      </nav>
      <div class="foot">{{ offline ? '浏览器本地存储' : '本机 SQLite 数据库' }}</div>
    </aside>
    <main class="main" :aria-busy="busy">
      <p v-if="busy" role="status">正在保存…</p>
      <div v-if="error" class="warning" role="alert">
        {{ error }} <button v-if="!ready" @click="load">重试</button
        ><button v-else @click="error = ''">关闭</button>
      </div>
      <p v-if="!ready && !error">正在加载运营数据…</p>
      <template v-if="ready"
        ><div :inert="busy">
          <KeepAlive><component :is="pages[active].component" :key="active" /></KeepAlive></div
      ></template>
    </main>
  </div>
</template>
