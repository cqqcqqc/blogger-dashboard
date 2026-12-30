<script setup lang="ts">
import { computed } from 'vue'
import { statuses } from './content'
import { db, today } from './store'
import { rollup, shiftDay } from './metrics'

import PlatformTag from './PlatformTag.vue'
import Kpis from './Kpis.vue'

const pending = computed(() =>
  db.events.filter((e) => e.status !== 'done').sort((a, b) => a.date.localeCompare(b.date)),
)
const week = computed(() =>
  db.events
    .filter((e) => e.date >= today.value && e.date < shiftDay(today.value, 7))
    .sort((a, b) => a.date.localeCompare(b.date)),
)
const stats = computed(() => ({
  已管理账号: db.accounts.length,
  '累计收益（元）': rollup(db.datas).money.toFixed(2),
  待发布内容: pending.value.length,
  灵感库储备: db.ideas.filter((i) => !i.used).length,
}))
</script>
<template>
  <section class="page active" id="page-dash">
    <h1 class="pt">总览看板</h1>
    <p class="pd">一眼看清本周排期、内容产出与各平台收益效率。</p>
    <div class="hint">
      💡 个人创作者无法拿到各平台自动发布接口，本平台采用「生成成品文案 → 你复制到各 App
      发布」的半自动模式，这是目前最现实稳定的玩法。
    </div>
    <div class="grid g4" id="kpis"><Kpis :items="stats" /></div>
    <div class="row" style="margin-top: 16px">
      <div class="card" style="flex: 1.4">
        <strong>🔥 未来七天排期</strong>
        <div id="weekList" style="margin-top: 10px">
          <div class="item" v-for="e in week" :key="e.id">
            <span><PlatformTag :code="e.platform" /> {{ e.title }}</span
            >{{ e.date.slice(5) }}
          </div>
          <p class="muted" v-if="!week.length">未来七天没有排期。</p>
        </div>
      </div>
      <div class="card" style="flex: 1">
        <strong>📌 待办提醒</strong>
        <div id="dashTodo" style="margin-top: 10px">
          <div class="item" v-for="e in pending.slice(0, 5)" :key="e.id">
            <span>{{ e.title }}</span
            >{{ statuses[e.status] }} · {{ e.date }}
          </div>
          <p class="muted" v-if="!pending.length">暂无待办。</p>
        </div>
      </div>
    </div>
  </section>
</template>
