import { ref, reactive, computed } from 'vue'
import { dateKey } from './metrics'
import type { Platform, statuses } from './content'
interface Row {
  id: string
}
interface Channel extends Row {
  platform: Platform
}
export interface Account extends Channel {
  name: string
  url: string
  fans: number
  perm: string
}
export interface Entry extends Channel {
  date: string
  title: string
  status: keyof typeof statuses
}
export interface Deal extends Channel {
  brand: string
  price: number
  date: string
  status: string
}
interface Data {
  events: Entry[]
  accounts: Account[]
  deals: Deal[]
  ideas: (Row & { text: string; cat: string; used: boolean | number; created: string })[]
  datas: (Channel & { fans: number; views: number; money: number; week: string })[]
  rivals: (Channel & { name: string; hit: string; created: string })[]
}
type Table = keyof Data
export const tables: Table[] = ['events', 'accounts', 'ideas', 'datas', 'rivals', 'deals']
export const db = reactive<Data>({
  events: [],
  accounts: [],
  ideas: [],
  datas: [],
  rivals: [],
  deals: [],
})
export const offline = location.protocol === 'file:'
export const ready = ref(false),
  error = ref(''),
  busy = ref(false),
  today = ref(dateKey())
export const due = computed(() => db.events.filter((e) => e.date === today.value))
export const uid = () =>
  crypto.randomUUID?.() ?? Date.now().toString(36) + Math.random().toString(36).slice(2)
const localKey = 'blogger_platform_v1'
export async function request<T>(
  path: string,
  body?: unknown,
  method = body === undefined ? 'GET' : 'POST',
): Promise<T> {
  const response = await fetch('/api/' + path, {
    method,
    headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!response.ok) throw Error('请求失败 ' + response.status)
  return response.json()
}
export async function load() {
  error.value = ''
  try {
    if (offline) {
      const local = JSON.parse(localStorage.getItem(localKey) ?? '{}')
      for (const table of tables)
        if (local[table] !== undefined && !Array.isArray(local[table])) throw Error()
      if (local.ckDone && local.events) {
        for (const event of local.events) if (local.ckDone[event.id]) event.status = 'done'
        delete local.ckDone
      }
      Object.assign(db, local)
    } else {
      const lists = await Promise.all(tables.map((t) => request<Row[]>(t)))
      if (!lists.every(Array.isArray)) throw Error()
      Object.assign(db, Object.fromEntries(tables.map((k, i) => [k, lists[i]])))
    }
    ready.value = true
  } catch {
    error.value = '读取运营数据失败，已暂停写入。请确认本地服务与数据文件可用。'
  }
}
// Commit to the interface only after the affected rows have been saved.
async function commit<K extends Table>(name: K, rows: Data[K], changes: Row[] | string) {
  if (!ready.value || busy.value) return false
  busy.value = true
  error.value = ''
  try {
    if (offline) localStorage.setItem(localKey, JSON.stringify({ ...db, [name]: rows }))
    else {
      const result =
        typeof changes === 'string'
          ? await request<{ ok: boolean }>(
              name + '/' + encodeURIComponent(changes),
              undefined,
              'DELETE',
            )
          : await request<{ ok: boolean }>(name, changes)
      if (!result.ok) throw Error()
    }
    db[name] = rows
    return true
  } catch {
    error.value = '未能保存。请检查服务或可用空间后重试。'
    return false
  } finally {
    busy.value = false
  }
}
export function put<K extends Table>(name: K, ...changes: Data[K][number][]) {
  const incoming = new Map(changes.map((row) => [row.id, row]))
  const rows = db[name].map((row) => {
    const updated = incoming.get(row.id)
    incoming.delete(row.id)
    return updated ?? row
  })
  return commit(name, [...incoming.values(), ...rows] as Data[K], changes)
}
export function remove<K extends Table>(name: K, id: string) {
  if (!confirm('确定删除这条记录吗？')) return false
  return commit(name, db[name].filter((row) => row.id !== id) as Data[K], id)
}
export function collect(text: string, cat: string) {
  return put('ideas', { id: uid(), text, cat, used: 0, created: dateKey() })
}
