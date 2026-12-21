/**
 * 도서 집계값(BookDetail) 보정 — 내 서재 항목이 바뀌었을 때 다시 요청하지 않고
 * shelf_count, rating_count, rating_avg, rating_distribution 을 즉시 고친다(낙관적 표시).
 *
 * 서버가 준 BookDetail 은 my_shelf(before)를 이미 반영한 값이므로, before → after 차이만 더한다.
 * 롤백되면 after 가 다시 before 와 같아지므로 자연스럽게 원래 값으로 돌아간다.
 */

export const RATING_SCALE = [5, 4, 3, 2, 1]

const round1 = (n) => Math.round(n * 10) / 10

/**
 * `{"1": n, ..., "5": n}` 형태로 정규화(없거나 잘못된 값은 0).
 * @param {Record<string|number, unknown>|null|undefined} raw
 * @returns {Record<string, number>}
 */
export function normalizeDistribution(raw) {
  const dist = {}
  for (let star = 1; star <= 5; star += 1) {
    const n = Number(raw?.[star] ?? raw?.[String(star)] ?? 0)
    dist[star] = Number.isFinite(n) && n > 0 ? Math.floor(n) : 0
  }
  return dist
}

/**
 * @param {Record<string, number>} dist  normalizeDistribution 결과
 * @returns {{count:number, avg:number|null}}
 */
export function summarizeDistribution(dist) {
  let count = 0
  let total = 0
  for (let star = 1; star <= 5; star += 1) {
    count += dist[star]
    total += star * dist[star]
  }
  return { count, avg: count ? round1(total / count) : null }
}

/**
 * 막대 그래프용 행 목록(5점 → 1점).
 * @returns {{star:number, count:number, percent:number}[]}
 */
export function distributionRows(rawDistribution) {
  const dist = normalizeDistribution(rawDistribution)
  const { count } = summarizeDistribution(dist)
  return RATING_SCALE.map((star) => ({
    star,
    count: dist[star],
    percent: count ? Math.round((dist[star] / count) * 100) : 0,
  }))
}

const validRating = (entry) => {
  const n = Number(entry?.rating)
  return Number.isInteger(n) && n >= 1 && n <= 5 ? n : null
}

/**
 * @param {object|null} book    BookDetail (서버 값, before 를 반영한 상태)
 * @param {object|null} before  서버가 준 my_shelf
 * @param {object|null} after   지금 화면에 보이는 내 서재 항목
 * @returns {object|null} 보정된 BookDetail (바뀐 것이 없으면 같은 객체)
 */
export function applyShelfDelta(book, before, after) {
  if (!book) return book
  const prevRating = validRating(before)
  const nextRating = validRating(after)
  const shelfDelta = (after ? 1 : 0) - (before ? 1 : 0)
  if (!shelfDelta && prevRating === nextRating) return book

  const next = { ...book, shelf_count: Math.max(0, (Number(book.shelf_count) || 0) + shelfDelta) }
  if (prevRating === nextRating) return next

  if (book.rating_distribution && typeof book.rating_distribution === 'object') {
    const dist = normalizeDistribution(book.rating_distribution)
    if (prevRating) dist[prevRating] = Math.max(0, dist[prevRating] - 1)
    if (nextRating) dist[nextRating] += 1
    const { count, avg } = summarizeDistribution(dist)
    return { ...next, rating_distribution: dist, rating_count: count, rating_avg: avg }
  }

  // 분포가 없으면 평균·개수로 근사한다.
  const prevCount = Number(book.rating_count) || 0
  const prevTotal = (Number(book.rating_avg) || 0) * prevCount
  const count = Math.max(0, prevCount - (prevRating ? 1 : 0) + (nextRating ? 1 : 0))
  const total = prevTotal - (prevRating ?? 0) + (nextRating ?? 0)
  return { ...next, rating_count: count, rating_avg: count ? round1(total / count) : null }
}
