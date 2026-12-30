<script setup lang="ts">
defineProps<{ items: Record<string, string | number> }>()
</script>
<template>
  <div class="kpi" v-for="(value, label) in items" :key="label">
    <div class="l">{{ label }}</div>
    <div class="v">{{ value }}</div>
  </div>
</template>
