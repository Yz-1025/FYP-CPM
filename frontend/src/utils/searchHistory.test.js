import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  SEARCH_HISTORY_KEY,
  addSearchHistory,
  clearSearchHistory,
  readSearchHistory,
  removeSearchHistory,
} from './searchHistory.js'

function memoryStorage(initial = {}) {
  const data = { ...initial }
  return {
    getItem(key) {
      return Object.prototype.hasOwnProperty.call(data, key) ? data[key] : null
    },
    setItem(key, value) {
      data[key] = String(value)
    },
    removeItem(key) {
      delete data[key]
    },
  }
}

describe('searchHistory', () => {
  it('returns an empty list when nothing is stored', () => {
    assert.deepEqual(readSearchHistory(memoryStorage()), [])
  })

  it('does not save a blank query', () => {
    const storage = memoryStorage()
    addSearchHistory('   ', storage)
    assert.deepEqual(readSearchHistory(storage), [])
  })

  it('stores newest queries first and deduplicates', () => {
    const storage = memoryStorage()
    addSearchHistory('平安膏', storage)
    addSearchHistory('HKC-00009', storage)
    addSearchHistory('平安膏', storage)
    assert.deepEqual(readSearchHistory(storage), ['平安膏', 'HKC-00009'])
  })

  it('keeps at most 8 queries', () => {
    const storage = memoryStorage()
    for (let i = 1; i <= 9; i += 1) addSearchHistory(`q${i}`, storage)
    assert.deepEqual(readSearchHistory(storage), ['q9', 'q8', 'q7', 'q6', 'q5', 'q4', 'q3', 'q2'])
  })

  it('removes one query and can clear all', () => {
    const storage = memoryStorage()
    addSearchHistory('a', storage)
    addSearchHistory('b', storage)
    removeSearchHistory('a', storage)
    assert.deepEqual(readSearchHistory(storage), ['b'])
    clearSearchHistory(storage)
    assert.deepEqual(readSearchHistory(storage), [])
    assert.equal(storage.getItem(SEARCH_HISTORY_KEY), null)
  })

  it('returns an empty list when stored JSON is invalid', () => {
    const storage = memoryStorage({ [SEARCH_HISTORY_KEY]: '{bad' })
    assert.deepEqual(readSearchHistory(storage), [])
  })
})
