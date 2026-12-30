<script setup lang="ts">
import { ref } from 'vue'
import { db, put, uid, today, collect } from './store'
import { IDEA_POOL, DAILY_TIPS, REPLY_SCRIPTS, DEAL_SCRIPTS, weeklyPlan, titles } from './content'
import { shiftDay } from './metrics'

import CopyButton from './CopyButton.vue'
const category = ref<keyof typeof IDEA_POOL>('探店'),
  chosen = ref(''),
  topic = ref('')
const suggestions = ref<string[]>([]),
  headlines = ref<string[]>([])
function genIdeas() {
  chosen.value = category.value
  suggestions.value = IDEA_POOL[category.value]
}
function saved(text: string) {
  return db.ideas.some((i) => i.text === text)
}
function genTitles() {
  if (!topic.value.trim()) return alert('先填写主题')
  headlines.value = titles(topic.value.trim())
}
async function genWeekPlan() {
  const monday = shiftDay(today.value, 7 - ((new Date(today.value + 'T12:00:00').getDay() + 6) % 7))
  const rows = weeklyPlan
    .map(({ off, title, platform }) => ({
      id: uid(),
      title,
      platform,
      status: 'todo' as const,
      date: shiftDay(monday, off),
    }))
    .filter(
      (r) =>
        !db.events.some(
          (e) => e.date === r.date && e.title === r.title && e.platform === r.platform,
        ),
    )
  if (!rows.length) return alert('下周排期已生成。')
  if (await put('events', ...rows)) alert('已添加 ' + rows.length + ' 条排期。')
}
</script>
<template>
  <section class="page active" id="page-assistant">
    <h1 class="pt">智能运营助手</h1>
    <p class="pd">按内容方向整理选题、标题、回复话术和一周排期。</p>

    <!-- 每日运营建议 -->
    <div class="card">
      <strong>🌅 今日运营建议</strong>
      <div id="dailyTip" style="margin-top: 10px">
        {{ DAILY_TIPS[new Date(today + 'T12:00:00').getDay()] }}
      </div>
    </div>

    <!-- 选题引擎 -->
    <div class="card">
      <strong>🎯 爆款选题引擎</strong>
      <p class="muted" style="margin: 4px 0 10px">
        选一个赛道，自动生成 6 个可直接拍的选题，一键收入灵感库。
      </p>
      <div class="row" style="align-items: center">
        <select id="ai_cat" v-model="category" style="flex: 1">
          <option value="探店">探店</option>
          <option value="好物">好物分享</option>
          <option value="穿搭">穿搭</option>
          <option value="教学">教学</option>
        </select>
        <button class="btn purple" @click="genIdeas()">✨ 生成选题</button>
      </div>
      <div id="aiIdeas" style="margin-top: 12px">
        <div class="item" v-for="item in suggestions" :key="item">
          <span>{{ item }}</span
          ><button class="btn mini" :disabled="saved(item)" @click="collect(item, chosen)">
            {{ saved(item) ? '已收录' : '收入灵感库' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 标题公式 -->
    <div class="card">
      <strong>📈 爆款标题公式改写器</strong>
      <p class="muted" style="margin: 4px 0 10px">
        输入你这条内容讲了啥，套用各平台爆款公式生成 5 个标题备选。
      </p>
      <div class="row" style="align-items: center">
        <input
          id="ai_topic"
          v-model="topic"
          style="flex: 2"
          placeholder="例：梨形身材秋冬怎么穿显高显瘦"
        />
        <button class="btn" @click="genTitles()">🚀 生成标题</button>
      </div>
      <div id="aiTitles" style="margin-top: 12px">
        <div class="item" v-for="s in headlines" :key="s">
          <span>{{ s }}</span
          ><CopyButton :text="s" />
        </div>
      </div>
    </div>

    <!-- 话术库 -->
    <div class="card">
      <strong>💬 现成话术库（一键复制）</strong>
      <div class="row">
        <div style="flex: 1">
          <h4 style="font-size: 13px; margin-bottom: 6px">评论区回复话术</h4>
          <div id="replyScripts">
            <div class="item" v-for="s in REPLY_SCRIPTS" :key="s">
              <span>{{ s }}</span
              ><CopyButton :text="s" />
            </div>
          </div>
        </div>
        <div style="flex: 1">
          <h4 style="font-size: 13px; margin-bottom: 6px">商单洽谈开场白</h4>
          <div id="dealScripts">
            <div class="item" v-for="s in DEAL_SCRIPTS" :key="s">
              <span>{{ s }}</span
              ><CopyButton :text="s" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 一键排期 -->
    <div class="card">
      <strong>📅 一键生成第一周完整排期</strong>
      <p class="muted" style="margin: 4px 0 10px">
        按"小红书探店/好物、抖音穿搭、B站教学"的合理节奏，直接帮你把下周排满。
      </p>
      <button class="btn green" @click="genWeekPlan()">🗓️ 帮我排满下周</button>
    </div>
  </section>
</template>
