import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  DEFAULT_PAGE_SIZE,
  homeQuery,
  parseHomeQuery,
  parseSearchQuery,
  searchQuery,
} from './listQuery.js'

describe('listQuery', () => {
  it('parses home filters and defaults page size to 24', () => {
    assert.deepEqual(parseHomeQuery({ dosage: '丸劑', photo: 'yes', page: '2' }), {
      dosage: '丸劑',
      photo: 'yes',
      page: 2,
      limit: DEFAULT_PAGE_SIZE,
    })
    assert.equal(DEFAULT_PAGE_SIZE, 24)
  })

  it('rejects invalid photo and page values', () => {
    assert.deepEqual(parseHomeQuery({ photo: 'maybe', page: '0', limit: '7' }), {
      dosage: '',
      photo: '',
      page: 1,
      limit: 24,
    })
  })

  it('omits empty home params when building a query', () => {
    assert.deepEqual(homeQuery({ dosage: '', photo: '', page: 1, limit: 24 }), {})
    assert.deepEqual(homeQuery({ dosage: '丸劑', photo: 'no', page: 3, limit: 48 }), {
      dosage: '丸劑',
      photo: 'no',
      page: '3',
      limit: '48',
    })
  })

  it('parses and builds search query params', () => {
    assert.deepEqual(parseSearchQuery({ q: ' 平安膏 ', page: '2', limit: '48' }), {
      q: '平安膏',
      page: 2,
      limit: 48,
    })
    assert.deepEqual(searchQuery({ q: '平安膏', page: 1, limit: 24 }), { q: '平安膏' })
  })
})
