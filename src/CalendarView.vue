<script setup lang="ts">
import { computed, ref, reactive } from 'vue'
import { PLATFORMS } from './content'
import { db, put, remove, uid, today } from './store'
import { dateKey } from './metrics'

import type { Entry } from './store'
const cursor = ref(new Date()),
  year = computed(() => cursor.value.getFullYear()),
  month = computed(() => cursor.value.getMonth())
const offset = computed(() => new Date(year.value, month.value, 1).getDay())
const cells = computed(() =>
  Array.from({ length: new Date(year.value, month.value + 1, 0).getDate() }, (_, i) => {
    const date = dateKey(new Date(year.value, month.value, i + 1))
    return { date, n: i + 1, entries: db.events.filter((e) => e.date === date) }
  }),
)
function moveCal(change: number) {
  cursor.value = new Date(year.value, month.value + change, 1)
}
function blank(date: string): Entry {
  return { id: '', date, platform: 'xhs', title: '', status: 'todo' }
}
const show = ref(false),
  form = reactive(blank(today.value))
function openEventForm(row?: Entry, date = today.value) {
  Object.assign(form, row ?? blank(date))
  show.value = true
}
async function saveEvent() {
  if (!form.title.trim() || !form.date) return alert('请填写标题和日期')
  if (await put('events', { ...form, title: form.title.trim(), id: form.id || uid() })) {
    cursor.value = new Date(form.date + 'T12:00:00')
    show.value = false
  }
}
async function del() {
  if (await remove('events', form.id)) show.value = false
}
</script>
<template>
  <section class="page active" id="page-cal">
    <h1 class="pt">内容日历与排期</h1>
    <p class="pd">按平台规划发布时间。点击日期格或下方按钮新建排期。</p>
    <div class="card">
      <div class="cal-head">
        <strong id="calTitle">{{ year }} 年 {{ month + 1 }} 月</strong>
        <div>
          <button class="btn ghost mini" @click="moveCal(-1)">◀ 上月</button>
          <button class="btn ghost mini" @click="moveCal(1)">下月 ▶</button>
          <button class="btn mini" style="margin-left: 8px" @click="openEventForm()">
            ＋ 新建排期
          </button>
        </div>
      </div>
      <div class="cal" id="calGrid">
        <div class="dow" v-for="d in '日一二三四五六'" :key="d">{{ d }}</div>
        <div class="cell other" v-for="n in offset" :key="'empty' + n"></div>
        <div
          class="cell"
          v-for="day in cells"
          :key="day.date"
          :class="{ today: day.date === today }"
        >
          <button class="btn ghost mini" @click="openEventForm(undefined, day.date)">
            {{ day.n }}
          </button>
          <button
            class="ev"
            v-for="event in day.entries"
            :key="event.id"
            :title="event.title"
            :style="{ background: 'var(--' + event.platform + ')' }"
            @click="openEventForm(event)"
          >
            {{ PLATFORMS[event.platform]?.name }} · {{ event.title }}
          </button>
        </div>
      </div>
    </div>
    <div class="card" id="eventForm" v-if="show">
      <strong id="eventFormTitle">{{ form.id ? '编辑排期' : '新建排期' }}</strong>
      <div class="row" style="margin-top: 6px">
        <div style="flex: 2">
          <label class="f">内容标题</label
          ><input id="ev_title" v-model="form.title" placeholder="例：望京新开宝藏咖啡馆探店" />
        </div>
        <div style="flex: 1">
          <label class="f">平台</label>
          <select id="ev_platform" v-model="form.platform">
            <option value="xhs">小红书 · 探店/好物</option>
            <option value="dy">抖音 · 穿搭</option>
            <option value="ks">快手</option>
            <option value="bili">哔哩哔哩 · 教学</option>
            <option value="wb">微博</option>
          </select>
        </div>
        <div style="flex: 1">
          <label class="f">日期</label><input type="date" id="ev_date" v-model="form.date" />
        </div>
        <div style="flex: 1">
          <label class="f">状态</label>
          <select id="ev_status" v-model="form.status">
            <option value="todo">待发布</option>
            <option value="doing">制作中</option>
            <option value="done">已发布</option>
          </select>
        </div>
      </div>
      <div style="margin-top: 12px">
        <button class="btn" @click="saveEvent()">保存排期</button>
        <button class="btn ghost" @click="show = false">取消</button
        ><button v-if="form.id" class="btn ghost" @click="del">删除排期</button>
      </div>
    </div>
  </section>
</template>
