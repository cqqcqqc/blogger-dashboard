<script setup lang="ts">
import { computed, reactive } from 'vue'
import { platforms, type Platform } from './content'
import { db, put, uid, today } from './store'
import { rollup } from './metrics'

import PlatformTag from './PlatformTag.vue'
import Kpis from './Kpis.vue'

const form = reactive({ platform: 'xhs' as Platform, fans: 0, views: 0, money: 0 })
const totals = computed(() => rollup(db.datas))
const reports = computed(() =>
  platforms.map((key) => ({ key, ...rollup(db.datas.filter((d) => d.platform === key)) })),
)
const stats = computed(() => ({
  累计涨粉: totals.value.fans,
  '累计收益（元）': totals.value.money.toFixed(2),
  录入日期数: new Set(db.datas.map((d) => d.week)).size,
  已发布内容: db.events.filter((e) => e.status === 'done').length,
}))
async function addData() {
  const fans = Number(form.fans),
    money = Number(form.money),
    views = Number(form.views)
  if (!fans && !money && !views) return alert('至少填写一项数据')
  if (
    await put('datas', {
      fans,
      money,
      views,
      platform: form.platform,
      week: today.value,
      id: uid(),
    })
  )
    form.fans = form.views = form.money = 0
}
</script>
<template>
  <section class="page active" id="page-data">
    <h1 class="pt">数据 & 收益看板</h1>
    <p class="pd">手动录入各平台数据（每周一次即可），自动算出每个平台的变现效率。</p>
    <div class="card">
      <strong>录入本周数据</strong>
      <div class="row" style="margin-top: 8px">
        <div style="flex: 1">
          <label class="f">平台</label>
          <select id="d_platform" v-model="form.platform">
            <option value="xhs">小红书</option>
            <option value="dy">抖音</option>
            <option value="ks">快手</option>
            <option value="bili">B站</option>
            <option value="wb">微博</option>
          </select>
        </div>
        <div style="flex: 1">
          <label class="f">本周涨粉数</label
          ><input id="d_fans" v-model="form.fans" type="number" placeholder="例 320" />
        </div>
        <div style="flex: 1">
          <label class="f">本周总播放/阅读</label
          ><input id="d_views" v-model="form.views" type="number" placeholder="例 12000" />
        </div>
        <div style="flex: 1">
          <label class="f">本周收益（元）</label
          ><input id="d_money" v-model="form.money" type="number" placeholder="例 150" />
        </div>
        <button class="btn green" style="height: 38px; margin-top: 22px" @click="addData()">
          录入
        </button>
      </div>
    </div>
    <div class="grid g4" id="dataKpis" style="margin-top: 16px"><Kpis :items="stats" /></div>
    <div class="card" style="margin-top: 16px">
      <strong>各平台收益效率对比</strong>
      <table style="margin-top: 8px">
        <thead>
          <tr>
            <th>平台</th>
            <th>累计涨粉</th>
            <th>累计播放</th>
            <th>累计收益(元)</th>
            <th>每万播放收益(元)</th>
          </tr>
        </thead>
        <tbody id="dataTable">
          <tr v-for="p in reports" :key="p.key">
            <td><PlatformTag :code="p.key" /></td>
            <td>{{ p.fans }}</td>
            <td>{{ p.views.toLocaleString() }}</td>
            <td>{{ p.money.toFixed(2) }}</td>
            <td>{{ p.views ? ((p.money * 10000) / p.views).toFixed(1) : '—' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
