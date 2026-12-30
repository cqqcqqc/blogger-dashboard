<script setup lang="ts">
import { computed, ref, reactive } from 'vue'
import { type Platform, flow } from './content'
import { db, put, remove, uid, today } from './store'
import { net } from './metrics'

import PlatformTag from './PlatformTag.vue'

import Kpis from './Kpis.vue'
import type { Deal } from './store'
const form = reactive({ brand: '', platform: 'xhs' as Platform, price: 0, status: flow[0] })
const calc = reactive({ price: 0, cut: 10, tax: 6 }),
  output = ref('')
const stats = computed(() => {
  const paid = db.deals.filter((d) => d.status === '已回款'),
    others = db.deals.filter((d) => d.status !== '已回款')
  const sum = (list: Deal[]) => list.reduce((a, d) => a + d.price, 0).toFixed(2)
  return {
    在途商单: others.length,
    '在途金额（元）': sum(others),
    已回款: paid.length + ' 笔',
    '累计回款（元）': sum(paid),
  }
})
async function addDeal() {
  if (!form.brand.trim()) return alert('请填写品牌')
  if (await put('deals', { ...form, id: uid(), date: today.value, price: Number(form.price) })) {
    form.brand = ''
    form.price = 0
  }
}
function cycle(d: Deal) {
  return put('deals', { ...d, status: flow[(flow.indexOf(d.status) + 1) % flow.length] })
}
function calcNet() {
  output.value =
    calc.price < 0 || [calc.cut, calc.tax].some((n) => n < 0 || n > 100)
      ? '请检查报价和百分比'
      : '到手约 ' + net(calc.price, calc.cut, calc.tax).toFixed(2) + ' 元'
}
</script>
<template>
  <section class="page active" id="page-deals">
    <h1 class="pt">商单管理</h1>
    <p class="pd">把每一笔商单从「接单」跟到「回款」，自动算你真正到手多少钱（扣平台抽成/税）。</p>

    <div class="grid g4" id="dealKpis" style="margin-bottom: 16px"><Kpis :items="stats" /></div>

    <div class="card">
      <strong>＋ 记一笔新商单</strong>
      <div class="row" style="margin-top: 8px">
        <div style="flex: 1.4">
          <label class="f">品牌/客户</label
          ><input id="dl_brand" v-model="form.brand" placeholder="例：某咖啡品牌" />
        </div>
        <div style="flex: 1">
          <label class="f">平台</label>
          <select id="dl_platform" v-model="form.platform">
            <option value="xhs">小红书</option>
            <option value="dy">抖音</option>
            <option value="ks">快手</option>
            <option value="bili">B站</option>
            <option value="wb">微博</option>
          </select>
        </div>
        <div style="flex: 1">
          <label class="f">报价(元)</label
          ><input id="dl_price" v-model="form.price" type="number" placeholder="例 2000" />
        </div>
        <div style="flex: 1">
          <label class="f">当前状态</label>
          <select id="dl_status" v-model="form.status">
            <option value="接谈中">接谈中</option>
            <option value="已确认">已确认</option>
            <option value="制作中">制作中</option>
            <option value="已发布">已发布</option>
            <option value="已回款">已回款</option>
          </select>
        </div>
        <button class="btn" style="height: 38px; margin-top: 22px" @click="addDeal()">保存</button>
      </div>
    </div>

    <!-- 到手金额计算器 -->
    <div class="card">
      <strong>🧮 到手金额计算器（试算）</strong>
      <div class="row" style="margin-top: 8px; align-items: center">
        <label class="f" style="margin: 0">报价</label
        ><input
          id="calc_price"
          v-model="calc.price"
          type="number"
          style="width: 110px"
          placeholder="2000"
        />
        <label class="f" style="margin: 0">平台抽成%</label
        ><input
          id="calc_cut"
          v-model="calc.cut"
          type="number"
          style="width: 90px"
          placeholder="10"
        />
        <label class="f" style="margin: 0">税点%</label
        ><input
          id="calc_tax"
          v-model="calc.tax"
          type="number"
          style="width: 90px"
          placeholder="6"
        />
        <button class="btn blue mini" @click="calcNet()">算到手</button>
        <span id="calcOut" style="font-weight: 800; color: var(--brand); font-size: 15px">{{
          output
        }}</span>
      </div>
    </div>

    <div class="card">
      <strong>📑 商单列表</strong>
      <table style="margin-top: 8px">
        <thead>
          <tr>
            <th>品牌</th>
            <th>平台</th>
            <th>报价</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody id="dealTable">
          <tr v-if="!db.deals.length">
            <td colspan="5" class="muted">暂无商单记录。</td>
          </tr>
          <tr v-for="d in db.deals" :key="d.id">
            <td>{{ d.brand }}</td>
            <td><PlatformTag :code="d.platform" /></td>
            <td>¥{{ d.price }}</td>
            <td>
              <b class="chip">{{ d.status }}</b>
            </td>
            <td>
              <button class="btn blue mini" @click="cycle(d)">
                {{ d.status === '已回款' ? '重新接洽' : '推进状态' }}
              </button>
              <button class="btn ghost mini" @click="remove('deals', d.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
