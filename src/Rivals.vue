<script setup lang="ts">
import { computed, ref } from 'vue'
import { type Platform, TRACK_WORDS } from './content'
import { db, put, remove, uid, today, collect, request, offline } from './store'

import PlatformTag from './PlatformTag.vue'

type Hot = { word: string }
const name = ref(''),
  hit = ref(''),
  platform = ref<Platform>('xhs'),
  hot = ref<Hot[]>([]),
  message = ref('')
const matches = computed(() =>
  hot.value
    .map((h) => ({
      ...h,
      track: Object.entries(TRACK_WORDS).find(([, words]) =>
        words.some((w) => h.word.includes(w)),
      )?.[0],
    }))
    .filter((h) => h.track),
)
async function loadHotlist() {
  if (offline) {
    message.value = '热榜需要本地服务。'
    return
  }
  message.value = '加载中…'
  try {
    const list = await request<{ ok: boolean; items: Hot[] }>('hot')
    if (!list.ok) throw Error()
    hot.value = list.items
    message.value = '更新于 ' + new Date().toLocaleTimeString()
  } catch {
    message.value = '热榜暂不可用，请稍后重试。'
  }
}
async function addHot(word: string) {
  if (await collect('热点：' + word, '其他')) message.value = '已加入灵感库'
}
async function addRival() {
  if (!name.value.trim()) return alert('请填写同行昵称')
  if (
    await put('rivals', {
      id: uid(),
      name: name.value,
      hit: hit.value,
      platform: platform.value,
      created: today.value,
    })
  )
    name.value = hit.value = ''
}
loadHotlist()
</script>
<template>
  <section class="page active" id="page-rival">
    <h1 class="pt">竞品监控</h1>
    <p class="pd">查看公开热榜，记录同行的选题和内容思路。</p>

    <!-- 热点雷达 -->
    <div class="card">
      <strong>🔥 今日热点雷达（百度热榜）</strong>
      <div
        style="
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin: 6px 0 10px;
        "
      >
        <span class="muted" id="hotMeta">{{ message }}</span>
        <button class="btn ghost mini" @click="loadHotlist()">🔄 刷新热点</button>
      </div>
      <div id="hotList">
        <div class="item" v-for="(row, i) in hot" :key="i">
          <span>{{ i + 1 }}. {{ row.word }}</span>
          <button class="btn ghost mini" @click="addHot(row.word)">收录为选题</button>
        </div>
      </div>
    </div>

    <!-- 赛道匹配 -->
    <div class="card">
      <strong>🎯 和我赛道相关的可蹭热点</strong>
      <p class="muted" style="margin: 4px 0 10px">按探店、美食、穿搭和教学等关键词匹配。</p>
      <div id="hotMatch">
        <p v-if="!matches.length" class="muted">暂无匹配结果。</p>
        <div v-for="m in matches" :key="m.word" class="item">
          <span>{{ m.word }}</span
          ><b class="chip">{{ m.track }}</b>
        </div>
      </div>
    </div>

    <!-- 竞品档案 -->
    <div class="card">
      <strong>🕵️ 同行账号档案</strong>
      <div class="row" style="margin-top: 6px">
        <div style="flex: 1.2">
          <input id="rv_name" v-model="name" placeholder="同行昵称，例：某某探店" />
        </div>
        <div style="flex: 1">
          <select id="rv_platform" v-model="platform">
            <option value="xhs">小红书</option>
            <option value="dy">抖音</option>
            <option value="ks">快手</option>
            <option value="bili">B站</option>
            <option value="wb">微博</option>
          </select>
        </div>
        <div style="flex: 2">
          <input id="rv_hit" v-model="hit" placeholder="他的爆款选题/打法，例：专拍人均50小店" />
        </div>
        <button class="btn purple" style="height: 38px; margin-top: 22px" @click="addRival()">
          ＋ 收录
        </button>
      </div>
      <div id="rvList" style="margin-top: 12px">
        <p v-if="!db.rivals.length" class="muted">暂无同行档案。</p>
        <div v-for="r in db.rivals" :key="r.id" class="item">
          <span><PlatformTag :code="r.platform" /> {{ r.name }}</span
          >{{ r.hit }} <button class="btn ghost mini" @click="remove('rivals', r.id)">删除</button>
        </div>
      </div>
    </div>
  </section>
</template>
