<script setup lang="ts">
import { ref } from 'vue'
import { offline, request } from './store'
import { PLATFORMS, platforms, template } from './content'

import CopyButton from './CopyButton.vue'
const source = ref(''),
  selected = ref([...platforms]),
  working = ref(false),
  message = ref('')
const cards = ref<{ name: string; text: string; tip?: string; title?: string }[]>([])
async function rewrite() {
  const text = source.value.trim(),
    keys = selected.value.slice()
  if (!text || !keys.length) return alert('请填写素材并选择平台')
  working.value = true
  message.value = '生成中…'
  cards.value = []
  try {
    if (offline) throw Error()
    const names = keys.map((k) => PLATFORMS[k].name)
    const response = await request<{ ok: boolean; text: string }>('ai', {
      prompt: '针对' + names.join('、') + '分别写一段文案，用【平台名】开头分段。素材如下\n' + text,
    })
    if (!response.ok || !response.text?.trim()) throw Error()
    cards.value = response.text
      .trim()
      .split(/\n(?=【)/)
      .map((text) => ({ name: 'AI 改写', text }))
    message.value = '已按所选平台生成'
  } catch {
    cards.value = keys.map((k) => ({
      name: PLATFORMS[k].name,
      tip: PLATFORMS[k].tips,
      ...template(k, text),
    }))
    message.value = 'AI 未配置或暂不可用，已使用本地模板。'
  } finally {
    working.value = false
  }
}
</script>
<template>
  <section class="page active" id="page-rewrite">
    <h1 class="pt">跨平台文案一键改写</h1>
    <p class="pd">
      把你的原始素材（一段大白话），自动生成 5 个平台风格的成品文案，直接复制粘贴发布。
    </p>
    <div class="card">
      <label class="f">原始素材（你拍了什么/想讲什么，随便写）</label>
      <textarea
        id="src_text"
        v-model="source"
        style="min-height: 110px"
        placeholder="例：今天去了望京一家新开的咖啡馆，环境日系，手冲耶加雪菲 32 元，蛋糕好吃但有点小，适合拍照，周末人多建议下午去。"
      ></textarea>
      <div class="row" style="margin-top: 8px; align-items: center">
        <label class="f" style="margin: 0">选择要生成的平台：</label>
        <span id="targets" style="display: flex; gap: 6px; flex-wrap: wrap"
          ><label v-for="key in platforms" :key="key"
            ><input type="checkbox" style="width: auto" v-model="selected" :value="key" />
            {{ PLATFORMS[key].name }}</label
          ></span
        >
        <button class="btn" style="margin-left: auto" @click="rewrite()" :disabled="working">
          🚀 一键生成各平台文案
        </button>
      </div>
    </div>
    <div id="rewriteOut">
      <p role="status">{{ message }}</p>
      <article class="out-card" v-for="(row, i) in cards" :key="i">
        <h4>
          {{ row.name }}
          <span
            ><CopyButton :text="row.text" label="复制文案" />
            <CopyButton v-if="row.title" :text="row.title" label="复制标题"
          /></span>
        </h4>
        <p class="muted">{{ row.tip }}</p>
        <pre>{{ row.text }}</pre>
      </article>
    </div>
  </section>
</template>
