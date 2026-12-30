<script setup lang="ts">
import { put, remove, due, busy, type Entry } from './store'

import PlatformTag from './PlatformTag.vue'

async function toggle(e: Entry, event: Event) {
  const box = event.target as HTMLInputElement
  if (!(await put('events', { ...e, status: box.checked ? 'done' : 'todo' })))
    box.checked = e.status === 'done'
}
</script>
<template>
  <section class="page active" id="page-checklist">
    <h1 class="pt">今日发布清单（半自动发布）</h1>
    <p class="pd">今天该发什么，按清单逐项打勾。文案去「跨平台改写」里生成。</p>
    <div class="card">
      <strong>📋 今日待发布任务</strong>
      <div id="ckList" style="margin-top: 10px">
        <p v-if="!due.length" class="muted">今日没有排期，可以在内容日历中新建。</p>
        <div v-for="e in due" class="ck" :class="{ done: e.status === 'done' }" :key="e.id">
          <input
            type="checkbox"
            :aria-label="e.title"
            :checked="e.status === 'done'"
            :disabled="busy"
            @change="toggle(e, $event)"
          />
          <div class="t" style="flex: 1"><PlatformTag :code="e.platform" /> {{ e.title }}</div>
          <button class="btn ghost mini" @click="remove('events', e.id)">删除</button>
        </div>
      </div>
    </div>
  </section>
</template>
