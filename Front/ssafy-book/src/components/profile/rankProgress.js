/**
 * 랭크 진행도 계산 (명세 §2: R1 0 / R2 50 / R3 200 / R4 500 / R5 1000점).
 * 랭크는 점수가 회수돼도 내려가지 않으므로 점수가 현재 랭크 기준보다 낮을 수 있다 → 0% 로 둔다.
 */
import { RANK_ORDER, getRank } from '@/utils/constants'

/**
 * @param {string} [rankCode]  'R1'~'R5' (모르면 R1)
 * @param {number} [reputation]
 * @returns {{
 *   current: ReturnType<typeof getRank>,
 *   next: ReturnType<typeof getRank> | null,
 *   points: number,
 *   percent: number,     // 0~100 정수 (현재 랭크 기준점 → 다음 랭크 기준점 구간)
 *   remaining: number,   // 다음 랭크까지 남은 점수 (최고 랭크면 0)
 *   isMax: boolean,
 * }}
 */
export function getRankProgress(rankCode, reputation = 0) {
  const points = Math.max(0, Math.floor(Number(reputation) || 0))
  const current = getRank(rankCode)
  const index = RANK_ORDER.indexOf(current.code)
  const nextCode = RANK_ORDER[index + 1]
  const next = nextCode ? getRank(nextCode) : null

  if (!next) return { current, next: null, points, percent: 100, remaining: 0, isMax: true }

  const span = next.minPoints - current.minPoints
  const gained = points - current.minPoints
  const percent = Math.min(100, Math.max(0, Math.floor((gained / span) * 100)))
  return {
    current,
    next,
    points,
    percent,
    remaining: Math.max(0, next.minPoints - points),
    isMax: false,
  }
}
