<script setup lang="ts">
import { PLATFORMS, type Platform } from './content'

defineProps<{ code: Platform }>()
</script>
<template>
  <span class="tag" :class="PLATFORMS[code]?.cls">{{ PLATFORMS[code]?.name ?? code }}</span>
</template>
