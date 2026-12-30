<script setup lang="ts">
import { computed, ref } from 'vue'
import { db, put, remove, collect } from './store'

const text = ref(''),
  cat = ref('探店'),
  filter = ref('all')
function filterIdea(f: string) {
  filter.value = f
}
const list = computed(() =>
  db.ideas.filter(
    (i) =>
      filter.value === 'all' || i.cat === filter.value || (filter.value === 'unused' && !i.used),
  ),
)
async function addIdea() {
  if (!text.value.trim()) return alert('请填写灵感')
  if (await collect(text.value.trim(), cat.value)) {
    text.value = ''
    filterIdea('all')
  }
}
</script>
<template>
  <section class="page active" id="page-ideas">
    <h1 class="pt">选题灵感库</h1>
    <p class="pd">随手记灵感，按赛道分类，标记是否已用，避免重复踩自己的题。</p>
    <div class="card">
      <div class="row">
        <div style="flex: 2">
          <input
            id="idea_input"
            @keyup.enter="addIdea"
            v-model="text"
            placeholder="记一个灵感：例「梨形身材秋冬遮胯穿搭公式」"
          />
        </div>
        <div style="flex: 1">
          <select id="idea_cat" v-model="cat">
            <option value="探店">探店</option>
            <option value="好物">好物分享</option>
            <option value="穿搭">穿搭</option>
            <option value="教学">教学</option>
            <option value="其他">其他</option>
          </select>
        </div>
        <button class="btn purple" @click="addIdea()">＋ 收录灵感</button>
      </div>
    </div>
    <div class="card">
      <div class="row" style="margin-bottom: 8px">
        <button class="btn ghost mini" @click="filterIdea('all')">全部</button>
        <button class="btn ghost mini" @click="filterIdea('探店')">探店</button>
        <button class="btn ghost mini" @click="filterIdea('好物')">好物</button>
        <button class="btn ghost mini" @click="filterIdea('穿搭')">穿搭</button>
        <button class="btn ghost mini" @click="filterIdea('教学')">教学</button>
        <button class="btn ghost mini" @click="filterIdea('unused')">未用过的</button>
      </div>
      <div id="ideaList">
        <p v-if="!list.length" class="muted">暂无符合条件的灵感。</p>
        <div class="item" v-for="i in list" :key="i.id">
          <span
            ><b class="chip">{{ i.cat }}</b> {{ i.text }}</span
          >
          <button class="btn ghost mini" @click="put('ideas', { ...i, used: i.used ? 0 : 1 })">
            {{ i.used ? '恢复未用' : '标记已用' }}
          </button>
          <button class="btn ghost mini" @click="remove('ideas', i.id)">删除</button>
        </div>
      </div>
    </div>
  </section>
</template>
