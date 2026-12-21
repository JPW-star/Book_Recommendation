import { describe, expect, it } from 'vitest'

import { getRankProgress } from '@/components/profile/rankProgress'
import { resolveBadge } from '@/components/profile/badges'

describe('getRankProgress', () => {
  it('현재 랭크 기준점에서 다음 랭크 기준점까지의 비율을 계산한다', () => {
    const p = getRankProgress('R2', 125) // 50 → 200 구간의 절반
    expect(p.current.code).toBe('R2')
    expect(p.next.code).toBe('R3')
    expect(p.percent).toBe(50)
    expect(p.remaining).toBe(75)
    expect(p.isMax).toBe(false)
  })

  it('R1 0점이면 0%, 남은 점수는 50점', () => {
    const p = getRankProgress('R1', 0)
    expect(p.percent).toBe(0)
    expect(p.remaining).toBe(50)
    expect(p.next.label).toBe('새싹')
  })

  it('최고 랭크(R5)는 100% 이고 다음 랭크가 없다', () => {
    const p = getRankProgress('R5', 1500)
    expect(p.isMax).toBe(true)
    expect(p.next).toBeNull()
    expect(p.percent).toBe(100)
    expect(p.remaining).toBe(0)
  })

  it('점수가 회수돼 현재 랭크 기준보다 낮아도 0% 로 고정한다(랭크는 내려가지 않음)', () => {
    const p = getRankProgress('R3', 120)
    expect(p.percent).toBe(0)
    expect(p.remaining).toBe(380)
  })

  it('랭크 갱신이 늦어 다음 기준을 넘었으면 100%, 남은 점수 0', () => {
    expect(getRankProgress('R1', 70)).toMatchObject({ percent: 100, remaining: 0 })
  })

  it('알 수 없는 값이나 음수는 R1·0점으로 본다', () => {
    const p = getRankProgress(undefined, -10)
    expect(p.current.code).toBe('R1')
    expect(p.points).toBe(0)
  })
})

describe('resolveBadge', () => {
  it('서버 값이 우선이고 PNG 가 있는 배지는 image 를 준다', () => {
    const b = resolveBadge({ code: 'THREAD_5', name: '서버 이름', icon: '💬', acquired_at: null })
    expect(b.name).toBe('서버 이름')
    expect(b.image).toBeTruthy()
  })

  it('code 만 있으면 기본 배지 표로 보충한다', () => {
    const b = resolveBadge('READ_10')
    expect(b).toMatchObject({ name: '열 권의 여정', icon: '📚', image: null })
  })

  it('모르는 code 는 기본 문구와 메달 이모지', () => {
    expect(resolveBadge('UNKNOWN')).toMatchObject({ name: '새 배지', icon: '🏅' })
  })
})
