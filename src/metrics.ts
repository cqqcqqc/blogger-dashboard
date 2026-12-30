export function dateKey(date = new Date()) {
  const pad = (n: number) => String(n).padStart(2, '0')
  return [date.getFullYear(), pad(date.getMonth() + 1), pad(date.getDate())].join('-')
}
export function shiftDay(date: string, days: number) {
  const d = new Date(date + 'T12:00:00')
  d.setDate(d.getDate() + days)
  return dateKey(d)
}
export function net(price: number, cut: number, tax: number) {
  return Math.round(price * (1 - cut / 100) * (1 - tax / 100) * 100) / 100
}
export function rollup(rows: { fans: number; views: number; money: number }[]) {
  return rows.reduce(
    (a, d) => ({
      fans: a.fans + Number(d.fans),
      views: a.views + Number(d.views),
      money: a.money + Number(d.money),
    }),
    { fans: 0, views: 0, money: 0 },
  )
}
