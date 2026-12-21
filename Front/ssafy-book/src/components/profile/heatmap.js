/**
 * 활동 히트맵(잔디) 계산 — GET /users/{username}/stats/ 의 `activity: {"YYYY-MM-DD": n}` 를
 * 일요일 시작 주(열) × 요일(행) 격자로 바꾼다. 날짜 계산은 UTC 로만 해서 실행 환경 시간대와 무관하다.
 */

const DAY_MS = 24 * 60 * 60 * 1000
const TIME_ZONE = 'Asia/Seoul'

export const WEEKDAY_LABELS = Object.freeze(['일', '월', '화', '수', '목', '금', '토'])

/** 강도 1~4 의 하한(하루 활동 수). 0 이면 강도 0. */
export const HEATMAP_THRESHOLDS = Object.freeze([1, 2, 4, 6])

/** @param {number} count @returns {0|1|2|3|4} */
export function activityLevel(count) {
  const n = Number(count) || 0
  let level = 0
  HEATMAP_THRESHOLDS.forEach((min, index) => {
    if (n >= min) level = index + 1
  })
  return level
}

const pad = (n) => String(n).padStart(2, '0')

/** @param {number} ms UTC 자정 타임스탬프 @returns {string} 'YYYY-MM-DD' */
export function toDateKey(ms) {
  const d = new Date(ms)
  return `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}`
}

/** 한국 시간 기준 오늘 'YYYY-MM-DD' */
export function todayKey(now = new Date()) {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', {
      timeZone: TIME_ZONE,
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    })
      .formatToParts(now)
      .map((p) => [p.type, p.value]),
  )
  return `${parts.year}-${parts.month}-${parts.day}`
}

/** 한국 시간 기준 올해 */
export function currentYear(now = new Date()) {
  return Number(todayKey(now).slice(0, 4))
}

/**
 * @typedef {{date:string, count:number, level:number, weekday:number, month:number, future:boolean}} HeatmapDay
 * @param {number} year
 * @param {Record<string, number>} [activity]  해당 연도 밖의 키·잘못된 값은 무시한다.
 * @param {{today?:string|null}} [options]  'YYYY-MM-DD' 보다 뒤 날짜는 future=true
 * @returns {{
 *   year:number, dayCount:number,
 *   weeks: (HeatmapDay|null)[][],             // 각 주는 7칸(일~토), 연도 밖 칸은 null
 *   monthLabels: {week:number, month:number, label:string}[],  // 그 달 1일이 들어 있는 주
 *   monthTotals: number[],                    // 1~12월 합계(인덱스 0 = 1월)
 *   total:number, activeDays:number, max:number,
 *   busiest: {date:string, count:number} | null,
 * }}
 */
export function buildHeatmap(year, activity = {}, { today = null } = {}) {
  const start = Date.UTC(year, 0, 1)
  const end = Date.UTC(year + 1, 0, 1)
  const source = activity && typeof activity === 'object' ? activity : {}

  const weeks = []
  const monthLabels = []
  const monthTotals = Array(12).fill(0)
  let week = Array(new Date(start).getUTCDay()).fill(null)
  let total = 0
  let activeDays = 0
  let busiest = null

  for (let t = start; t < end; t += DAY_MS) {
    const d = new Date(t)
    const date = toDateKey(t)
    const month = d.getUTCMonth() + 1
    const raw = Number(source[date])
    const count = Number.isFinite(raw) && raw > 0 ? Math.floor(raw) : 0

    if (d.getUTCDate() === 1) monthLabels.push({ week: weeks.length, month, label: `${month}월` })
    week.push({
      date,
      count,
      level: activityLevel(count),
      weekday: d.getUTCDay(),
      month,
      future: Boolean(today) && date > today,
    })

    total += count
    monthTotals[month - 1] += count
    if (count > 0) activeDays += 1
    if (count > (busiest?.count ?? 0)) busiest = { date, count }

    if (week.length === 7) {
      weeks.push(week)
      week = []
    }
  }
  if (week.length) weeks.push([...week, ...Array(7 - week.length).fill(null)])

  return {
    year,
    dayCount: Math.round((end - start) / DAY_MS),
    weeks,
    monthLabels,
    monthTotals,
    total,
    activeDays,
    max: busiest?.count ?? 0,
    busiest,
  }
}
