<script setup lang="ts">
import { ref, computed } from 'vue'
import { BANNED_WORDS } from './content'

const text = ref(''),
  checked = ref(false)
const hits = computed(() => BANNED_WORDS.filter((w) => text.value.includes(w)))
function checkBanned() {
  if (text.value.trim()) checked.value = true
  else alert('请先粘贴文案')
}
</script>
<template>
  <section class="page active" id="page-banned">
    <h1 class="pt">违禁词 / 限流词检测</h1>
    <p class="pd">发文案前先扫一遍，避免踩平台广告法敏感词被限流。粘贴你写好的文案：</p>
    <div class="card">
      <textarea
        id="ban_input"
        @input="checked = false"
        v-model="text"
        style="min-height: 120px"
        placeholder="把你准备发的小红书/抖音文案粘到这里…"
      ></textarea>
      <div style="margin-top: 10px">
        <button class="btn purple" @click="checkBanned()">🔍 检测违禁词</button>
      </div>
      <div id="banOut" style="margin-top: 12px">
        <template v-if="checked"
          ><p>{{ hits.length ? '建议检查以下词语' : '未匹配到词库中的词语。' }}</p>
          <span class="chip" v-for="w in hits" :key="w">{{ w }}</span>
          <p class="muted">仅按词库匹配，仍需结合语境和平台规则判断。</p></template
        >
      </div>
    </div>
  </section>
</template>
