import { describe, expect, it } from 'vitest'

import { activityLevel, buildHeatmap, currentYear, todayKey } from '@/components/profile/heatmap'

const days = (heatmap) => heatmap.weeks.flat().filter(Boolean)

describe('activityLevel', () => {
  it.each([
    [0, 0],
    [-3, 0],
    [1, 1],
    [2, 2],
    [3, 2],
    [4, 3],
    [5, 3],
    [6, 4],
    [40, 4],
  ])('%i회 → 강도 %i', (count, level) => {
    expect(activityLevel(count)).toBe(level)
  })
})

describe('buildHeatmap', () => {
  it('평년은 365일, 모든 주는 7칸이다', () => {
    const h = buildHeatmap(2025, {})
    expect(h.dayCount).toBe(365)
    expect(days(h)).toHaveLength(365)
    expect(h.weeks.every((w) => w.length === 7)).toBe(true)
  })

  it('윤년 2024 는 366일이고 2월 29일이 있다', () => {
    const h = buildHeatmap(2024, { '2024-02-29': 3 })
    expect(h.dayCount).toBe(366)
    expect(days(h)).toHaveLength(366)
    expect(days(h).find((d) => d.date === '2024-02-29')).toMatchObject({ count: 3, level: 2 })
  })

  it.each([
    [2023, 0], // 1월 1일 일요일 → 앞 빈칸 없음
    [2024, 1], // 월요일
    [2025, 3], // 수요일
    [2022, 6], // 토요일
  ])('%i년은 1월 1일 앞에 빈칸 %i개를 둔다', (year, leading) => {
    const first = buildHeatmap(year).weeks[0]
    expect(first.slice(0, leading).every((cell) => cell === null)).toBe(true)
    expect(first[leading]).toMatchObject({ date: `${year}-01-01`, weekday: leading })
  })

  it('마지막 주의 12월 31일 뒤는 null 로 채운다', () => {
    const h = buildHeatmap(2025) // 2025-12-31 은 수요일
    const last = h.weeks[h.weeks.length - 1]
    expect(last[3]).toMatchObject({ date: '2025-12-31' })
    expect(last.slice(4).every((cell) => cell === null)).toBe(true)
  })

  it('합계·활동일·월별 합계·가장 활발한 날을 센다', () => {
    const h = buildHeatmap(2025, {
      '2025-01-03': 2,
      '2025-01-20': 1,
      '2025-03-05': 7,
      '2025-12-31': 1,
    })
    expect(h.total).toBe(11)
    expect(h.activeDays).toBe(4)
    expect(h.max).toBe(7)
    expect(h.busiest).toEqual({ date: '2025-03-05', count: 7 })
    expect(h.monthTotals[0]).toBe(3)
    expect(h.monthTotals[2]).toBe(7)
    expect(h.monthTotals[11]).toBe(1)
  })

  it('연도 밖의 키, 잘못된 날짜, 숫자가 아닌 값은 무시한다', () => {
    const h = buildHeatmap(2025, {
      '2024-12-31': 5,
      '2026-01-01': 5,
      '2025-13-01': 5,
      'not-a-date': 5,
      '2025-04-01': 'abc',
      '2025-04-02': -2,
      '2025-04-03': '2',
    })
    expect(h.total).toBe(2)
    expect(h.activeDays).toBe(1)
  })

  it('월 라벨은 그 달 1일이 들어 있는 주를 가리킨다', () => {
    const h = buildHeatmap(2025)
    expect(h.monthLabels).toHaveLength(12)
    expect(h.monthLabels[0]).toEqual({ week: 0, month: 1, label: '1월' })
    const feb = h.monthLabels[1]
    expect(h.weeks[feb.week].some((d) => d?.date === '2025-02-01')).toBe(true)
  })

  it('today 이후 날짜는 future 로 표시한다', () => {
    const h = buildHeatmap(2025, {}, { today: '2025-06-15' })
    const all = days(h)
    expect(all.find((d) => d.date === '2025-06-15').future).toBe(false)
    expect(all.find((d) => d.date === '2025-06-16').future).toBe(true)
  })

  it('activity 가 null 이어도 빈 격자를 만든다', () => {
    expect(buildHeatmap(2025, null).total).toBe(0)
  })
})

describe('todayKey / currentYear', () => {
  it('한국 시간 기준으로 날짜를 정한다(UTC 15시 = KST 다음날 0시)', () => {
    const now = new Date(Date.UTC(2025, 11, 31, 15, 0, 0))
    expect(todayKey(now)).toBe('2026-01-01')
    expect(currentYear(now)).toBe(2026)
  })
})
