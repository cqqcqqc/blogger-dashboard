<script setup lang="ts">
import { ref, reactive } from 'vue'
import { offline, request } from './store'

const cfg = reactive({ ai_base: '', ai_key: '', ai_model: 'deepseek-chat' })
const loaded = ref(false),
  saving = ref(false),
  message = ref('')
async function load() {
  try {
    const data = await request<typeof cfg>('config')
    Object.assign(cfg, data, { ai_model: data.ai_model || 'deepseek-chat' })
    loaded.value = true
  } catch {
    message.value = '无法读取配置，请检查服务后刷新。'
  }
}
if (!offline) load()
async function saveAiConfig() {
  saving.value = true
  try {
    await request('config', cfg)
    message.value = '已保存在本机'
    return true
  } catch {
    message.value = '保存失败，请检查服务。'
    return false
  } finally {
    saving.value = false
  }
}
async function testAi() {
  if (!(await saveAiConfig())) return
  saving.value = true
  message.value = '测试中…'
  try {
    const res = await request<{ ok: boolean; text: string; error?: string }>('ai', {
      prompt: '请回复连接成功',
    })
    message.value = res.ok ? '连接成功' : res.error || '连接失败，请检查配置。'
  } catch {
    message.value = '无法连接，请稍后重试。'
  } finally {
    saving.value = false
  }
}
</script>
<template>
  <section class="page active" id="page-settings">
    <h1 class="pt">设置 / AI</h1>
    <p class="pd">
      配置你的大模型 API，让「跨平台改写」从模板升级成真正的 AI 生成。支持 DeepSeek / 豆包 / 通义等
      OpenAI 兼容接口。
    </p>
    <p v-if="offline">独立版使用本地模板。启动 Flask 服务后可配置 AI。</p>
    <div v-else class="card">
      <strong>🔑 AI 接口配置</strong>
      <div class="row" style="margin-top: 8px">
        <div style="flex: 1.6">
          <label class="f">API 地址 (base_url)</label>
          <input id="ai_base" v-model="cfg.ai_base" placeholder="例：https://api.deepseek.com/v1" />
        </div>
        <div style="flex: 1">
          <label class="f">模型名</label>
          <input id="ai_model" v-model="cfg.ai_model" placeholder="deepseek-chat" />
        </div>
      </div>
      <div class="row" style="margin-top: 6px">
        <div style="flex: 1.6">
          <label class="f">API Key</label>
          <input
            id="ai_key"
            v-model="cfg.ai_key"
            type="password"
            placeholder="sk-xxxx（只存在你本机 config.json）"
          />
        </div>
      </div>
      <div style="margin-top: 10px">
        <button class="btn green" @click="saveAiConfig()" :disabled="!loaded || saving">
          💾 保存配置
        </button>
        <button class="btn blue mini" @click="testAi()" :disabled="!loaded || saving">
          🧪 测试连接
        </button>
        <span id="aiCfgMsg" style="margin-left: 8px; font-size: 13px">{{ message }}</span>
      </div>
      <p class="muted" style="margin-top: 10px">
        💡 没配 Key 也能用：改写功能会自动回退到内置模板。配了 Key 之后，「跨平台改写」就是真 AI
        帮你按各平台风格生成。
      </p>
    </div>
  </section>
</template>
