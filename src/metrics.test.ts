import test from 'node:test'
import assert from 'node:assert/strict'
import { shiftDay, rollup, net } from './metrics.ts'
test('local date boundaries', () => {
  assert.equal(shiftDay('2028-02-28', 1), '2028-02-29')
  assert.equal(shiftDay('2026-12-31', 1), '2027-01-01')
})
test('revenue and growth', () => {
  assert.equal(net(2000, 10, 6), 1692)
  assert.deepEqual(
    rollup([
      { fans: 5, views: 200, money: 15 },
      { fans: -1, views: 10, money: 3 },
    ]),
    { fans: 4, views: 210, money: 18 },
  )
})
