<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{ text: string; label?: string }>()
const copied = ref(false)
async function copy() {
  try {
    await navigator.clipboard.writeText(props.text)
    copied.value = true
    setTimeout(() => (copied.value = false), 1500)
  } catch {
    prompt('请手动复制以下内容', props.text)
  }
}
</script>
<template>
  <button class="btn ghost mini" @click="copy">{{ copied ? '已复制' : (label ?? '复制') }}</button>
</template>
