import { describe, expect, it } from 'vitest'

import {
  applyShelfDelta,
  distributionRows,
  normalizeDistribution,
  summarizeDistribution,
} from '@/components/book/bookStats'

const BOOK = {
  id: 1,
  shelf_count: 10,
  rating_count: 4,
  rating_avg: 4,
  rating_distribution: { 1: 0, 2: 0, 3: 1, 4: 2, 5: 1 },
}

describe('distribution helpers', () => {
  it('normalizeDistribution 은 1~5 키를 모두 채운다', () => {
    expect(normalizeDistribution({ 5: '3', 2: -1, x: 9 })).toEqual({ 1: 0, 2: 0, 3: 0, 4: 0, 5: 3 })
    expect(normalizeDistribution(null)).toEqual({ 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 })
  })

  it('summarizeDistribution 은 개수와 소수 1자리 평균을 낸다', () => {
    expect(summarizeDistribution(normalizeDistribution({ 5: 2, 4: 1 }))).toEqual({
      count: 3,
      avg: 4.7,
    })
    expect(summarizeDistribution(normalizeDistribution({}))).toEqual({ count: 0, avg: null })
  })

  it('distributionRows 는 5점부터 비율과 함께 돌려준다', () => {
    const rows = distributionRows({ 5: 1, 4: 3 })
    expect(rows.map((r) => r.star)).toEqual([5, 4, 3, 2, 1])
    expect(rows[0]).toEqual({ star: 5, count: 1, percent: 25 })
    expect(rows[1]).toEqual({ star: 4, count: 3, percent: 75 })
    expect(rows[4]).toEqual({ star: 1, count: 0, percent: 0 })
  })
})

describe('applyShelfDelta', () => {
  it('바뀐 게 없으면 같은 객체를 돌려준다', () => {
    const entry = { status: 'READ', rating: 4 }
    expect(applyShelfDelta(BOOK, entry, { ...entry })).toBe(BOOK)
    expect(applyShelfDelta(null, null, entry)).toBeNull()
  })

  it('서재에 새로 담으면 shelf_count +1, 별점이 있으면 분포·평균도 반영한다', () => {
    const next = applyShelfDelta(BOOK, null, { status: 'READ', rating: 1 })
    expect(next.shelf_count).toBe(11)
    expect(next.rating_count).toBe(5)
    expect(next.rating_distribution[1]).toBe(1)
    expect(next.rating_avg).toBe(3.4) // (3 + 8 + 5 + 1) / 5
  })

  it('별점을 바꾸면 이전 별점을 빼고 새 별점을 더한다', () => {
    const next = applyShelfDelta(BOOK, { status: 'READ', rating: 5 }, { status: 'READ', rating: 3 })
    expect(next.shelf_count).toBe(10)
    expect(next.rating_count).toBe(4)
    expect(next.rating_distribution).toMatchObject({ 3: 2, 5: 0 })
    expect(next.rating_avg).toBe(3.5)
  })

  it('서재에서 빼면 shelf_count -1, 별점도 빠진다', () => {
    const next = applyShelfDelta(BOOK, { status: 'READ', rating: 4 }, null)
    expect(next.shelf_count).toBe(9)
    expect(next.rating_count).toBe(3)
    expect(next.rating_distribution[4]).toBe(1)
  })

  it('마지막 별점이 빠지면 평균은 null', () => {
    const book = { ...BOOK, rating_count: 1, rating_avg: 5, rating_distribution: { 5: 1 } }
    const next = applyShelfDelta(
      book,
      { status: 'READ', rating: 5 },
      { status: 'READ', rating: null },
    )
    expect(next.rating_count).toBe(0)
    expect(next.rating_avg).toBeNull()
  })

  it('분포가 없으면 평균·개수로 근사한다', () => {
    const book = { shelf_count: 2, rating_count: 2, rating_avg: 4 }
    const next = applyShelfDelta(book, null, { status: 'READ', rating: 1 })
    expect(next).toMatchObject({ shelf_count: 3, rating_count: 3, rating_avg: 3 })
  })
})
