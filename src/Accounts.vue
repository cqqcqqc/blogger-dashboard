<script setup lang="ts">
import { reactive } from 'vue'
import { PLATFORMS } from './content'
import { db, put, remove, uid } from './store'

import PlatformTag from './PlatformTag.vue'

import type { Account } from './store'
function blank(): Account {
  return { id: '', platform: 'xhs', name: '', url: '', fans: 0, perm: '未开通' }
}
const form = reactive(blank())
function edit(a: Account) {
  Object.assign(form, a)
  window.scrollTo({ top: 0 })
}
function reset() {
  Object.assign(form, blank())
}
async function addAccount() {
  if (!form.name.trim()) return alert('请填写账号昵称')
  if (
    await put('accounts', {
      ...form,
      id: form.id || uid(),
      name: form.name.trim(),
      fans: Number(form.fans) || 0,
    })
  )
    reset()
}
async function del(id: string) {
  if ((await remove('accounts', id)) && form.id === id) reset()
}
async function pasteTo() {
  try {
    form.url = await navigator.clipboard.readText()
  } catch {
    form.url = prompt('请粘贴主页链接', form.url) ?? form.url
  }
}
</script>
<template>
  <section class="page active" id="page-accounts">
    <h1 class="pt">账号管理</h1>
    <p class="pd">
      把你的各平台账号登记成「名片」，关联粉丝数与带货权限。仅保存手动录入的信息，无需登录平台账号。
    </p>
    <div class="card">
      <strong>＋ 登记一个账号</strong>
      <div class="row" style="margin-top: 8px">
        <div style="flex: 1">
          <label class="f">平台</label>
          <select id="ac_platform" v-model="form.platform">
            <option value="xhs">小红书</option>
            <option value="dy">抖音</option>
            <option value="ks">快手</option>
            <option value="bili">哔哩哔哩</option>
            <option value="wb">微博</option>
          </select>
        </div>
        <div style="flex: 1.4">
          <label class="f">账号昵称 / 主页名</label
          ><input id="ac_name" v-model="form.name" placeholder="例：小红薯探店日记" />
        </div>
        <div style="flex: 1.4">
          <label class="f">主页链接（选填）</label>
          <div style="display: flex; gap: 6px">
            <input id="ac_url" v-model="form.url" placeholder="https://..." style="flex: 1" />
            <button class="btn ghost mini" type="button" @click="pasteTo()" title="从剪贴板粘贴">
              📋 粘贴
            </button>
          </div>
        </div>
        <div style="flex: 1">
          <label class="f">当前粉丝数</label
          ><input id="ac_fans" v-model="form.fans" type="number" placeholder="例 12000" />
        </div>
        <div style="flex: 1">
          <label class="f">变现权限</label>
          <select id="ac_perm" v-model="form.perm">
            <option value="未开通">未开通</option>
            <option value="已开通">已开通(橱窗/星图/蒲公英)</option>
            <option value="申请中">申请中</option>
          </select>
        </div>
        <button
          id="ac_submit"
          class="btn"
          style="height: 38px; margin-top: 22px"
          @click="addAccount()"
        >
          {{ form.id ? '保存修改' : '保存账号' }}</button><button
          v-if="form.id"
          class="btn ghost"
          @click="reset"
        >
          取消
        </button>
      </div>
    </div>
    <div class="card">
      <strong
        >📇 我的账号名片（<span id="ac_count">{{ db.accounts.length }}</span> 个）</strong
      >
      <div class="grid g2" id="acList" style="margin-top: 10px">
        <p v-if="!db.accounts.length" class="muted">暂无账号，请在上方添加。</p>
        <article class="card" v-for="a in db.accounts" :key="a.id">
          <PlatformTag :code="a.platform" /> <strong>{{ a.name }}</strong> ·
          {{ PLATFORMS[a.platform]?.role }}
          <div class="item">粉丝 {{ a.fans?.toLocaleString() }} · {{ a.perm }}</div>
          <p class="muted">{{ a.url }}</p>
          <button class="btn ghost mini" @click="edit(a)">编辑</button>
          <button class="btn ghost mini" @click="del(a.id)">删除</button>
        </article>
      </div>
    </div>
  </section>
</template>
