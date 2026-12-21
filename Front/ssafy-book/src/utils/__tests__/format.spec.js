import { describe, expect, it } from 'vitest'

import {
  formatDate,
  formatNumber,
  formatRating,
  formatRelative,
  getDisplayRating,
  truncate,
} from '@/utils/format'
import { safeRedirect } from '@/utils/redirect'
import { getNextRank, getRank } from '@/utils/constants'

describe('formatDate', () => {
  it('날짜 전용 문자열은 시간대 변환 없이 쓴다', () => {
    expect(formatDate('2025-01-03')).toBe('2025년 1월 3일')
    expect(formatDate('2025-01-03', { style: 'dot' })).toBe('2025.01.03')
    expect(formatDate('2025-01-03', { style: 'short', withTime: true })).toBe('1월 3일')
  })

  it('시각은 서울 시간 기준으로 표시한다', () => {
    // UTC 15:30 = KST 다음 날 00:30
    expect(formatDate('2025-01-02T15:30:00Z', { style: 'dot', withTime: true })).toBe(
      '2025.01.03 00:30',
    )
  })

  it('잘못된 값은 빈 문자열', () => {
    expect(formatDate(null)).toBe('')
    expect(formatDate('not a date')).toBe('')
  })
})

describe('formatRelative', () => {
  const now = new Date('2025-06-15T12:00:00Z')

  it.each([
    ['2025-06-15T11:59:30Z', '방금 전'],
    ['2025-06-15T11:55:00Z', '5분 전'],
    ['2025-06-15T09:00:00Z', '3시간 전'],
    ['2025-06-13T12:00:00Z', '2일 전'],
    ['2025-06-01T12:00:00Z', '6월 1일'],
    ['2024-12-31T03:00:00Z', '2024.12.31'],
  ])('%s → %s', (value, expected) => {
    expect(formatRelative(value, now)).toBe(expected)
  })

  it('미래 시각은 방금 전으로 본다', () => {
    expect(formatRelative('2025-06-15T12:10:00Z', now)).toBe('방금 전')
  })
})

describe('truncate', () => {
  it('길이를 넘으면 자르고 말줄임표를 붙인다', () => {
    expect(truncate('가나다라마바사', 3)).toBe('가나다…')
    expect(truncate('짧은 글', 10)).toBe('짧은 글')
    expect(truncate('', 3)).toBe('')
  })

  it('이모지를 반으로 자르지 않는다', () => {
    expect(truncate('🌱🌸🍃', 2)).toBe('🌱🌸…')
  })
})

describe('formatNumber / formatRating', () => {
  it('천 단위 구분과 한국어 축약', () => {
    expect(formatNumber(1234)).toBe('1,234')
    expect(formatNumber(12345, { compact: true })).toBe('1.2만')
    expect(formatNumber(999, { compact: true })).toBe('999')
    expect(formatNumber(null)).toBe('0')
  })

  it('별점은 소수 한 자리, 없으면 -', () => {
    expect(formatRating(4)).toBe('4.0')
    expect(formatRating('3.66')).toBe('3.7')
    expect(formatRating(null)).toBe('-')
  })

  it('사용자 별점이 없으면 알라딘 평점(0~10)을 5점 만점으로 바꾼다', () => {
    expect(getDisplayRating({ rating_avg: 4.2, rating_count: 3, customer_review_rank: 8 })).toEqual(
      { value: 4.2, count: 3, source: 'users' },
    )
    expect(
      getDisplayRating({ rating_avg: null, rating_count: 0, customer_review_rank: 9 }),
    ).toEqual({ value: 4.5, count: 0, source: 'aladin' })
  })
})

describe('safeRedirect', () => {
  it.each([
    ['/books/3', '/books/3'],
    ['/threads?tab=hot', '/threads?tab=hot'],
    ['//evil.com', '/'],
    ['https://evil.com', '/'],
    ['/\\evil.com', '/'],
    ['/signin?redirect=/x', '/'],
    [undefined, '/'],
    [['/ai', '/x'], '/ai'],
  ])('%s → %s', (value, expected) => {
    expect(safeRedirect(value)).toBe(expected)
  })
})

describe('ranks', () => {
  it('알 수 없는 랭크는 R1, 다음 랭크까지 남은 점수 계산', () => {
    expect(getRank('R9').label).toBe('씨앗')
    expect(getNextRank('R2', 120)).toMatchObject({ code: 'R3', label: '잎새', remaining: 80 })
    expect(getNextRank('R5', 2000)).toBeNull()
  })
})
