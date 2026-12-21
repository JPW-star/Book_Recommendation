/**
 * 표시용 포맷 함수. 날짜는 한국 시간(Asia/Seoul) 기준으로 보여 준다.
 * 'YYYY-MM-DD'(pubdate, read_date 등 날짜 전용 값)는 시간대 변환 없이 그대로 해석한다.
 */

const TIME_ZONE = 'Asia/Seoul'
const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/

const SECOND = 1000
const MINUTE = 60 * SECOND
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

/** @returns {{y:number,m:number,d:number,hh:number,mm:number}|null} 서울 기준 날짜 구성요소 */
function toParts(value) {
  if (value === null || value === undefined || value === '') return null
  if (typeof value === 'string') {
    const match = DATE_ONLY.exec(value)
    if (match) return { y: +match[1], m: +match[2], d: +match[3], hh: 0, mm: 0, dateOnly: true }
  }
  const date = value instanceof Date ? value : new Date(value)
  if (Number.isNaN(date.getTime())) return null
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', {
      timeZone: TIME_ZONE,
      year: 'numeric',
      month: 'numeric',
      day: 'numeric',
      hour: 'numeric',
      minute: 'numeric',
      hourCycle: 'h23',
    })
      .formatToParts(date)
      .map((p) => [p.type, p.value]),
  )
  return { y: +parts.year, m: +parts.month, d: +parts.day, hh: +parts.hour, mm: +parts.minute }
}

const pad = (n) => String(n).padStart(2, '0')

/**
 * @param {string|number|Date|null|undefined} value
 * @param {{style?:'long'|'short'|'dot', withTime?:boolean}} [options]
 *   long: '2025년 1월 3일' (기본) · short: '1월 3일' · dot: '2025.01.03'
 * @returns {string} 값이 없거나 잘못되면 ''
 */
export function formatDate(value, { style = 'long', withTime = false } = {}) {
  const p = toParts(value)
  if (!p) return ''
  let text
  if (style === 'dot') text = `${p.y}.${pad(p.m)}.${pad(p.d)}`
  else if (style === 'short') text = `${p.m}월 ${p.d}일`
  else text = `${p.y}년 ${p.m}월 ${p.d}일`
  if (withTime && !p.dateOnly) text += ` ${pad(p.hh)}:${pad(p.mm)}`
  return text
}

/**
 * '방금 전' / 'n분 전' / 'n시간 전' / 'n일 전', 7일이 지나면 날짜(올해면 '1월 3일', 아니면 '2024.01.03').
 * @param {string|number|Date} value
 * @param {number|Date} [now]
 */
export function formatRelative(value, now = Date.now()) {
  if (value === null || value === undefined || value === '') return ''
  const date = value instanceof Date ? value : new Date(value)
  const time = date.getTime()
  if (Number.isNaN(time)) return ''
  const nowTime = now instanceof Date ? now.getTime() : now
  const diff = nowTime - time

  if (diff < MINUTE) return '방금 전'
  if (diff < HOUR) return `${Math.floor(diff / MINUTE)}분 전`
  if (diff < DAY) return `${Math.floor(diff / HOUR)}시간 전`
  if (diff < 7 * DAY) return `${Math.floor(diff / DAY)}일 전`

  const sameYear = toParts(date)?.y === toParts(new Date(nowTime))?.y
  return formatDate(date, { style: sameYear ? 'short' : 'dot' })
}

/**
 * 문자 단위(이모지·한글 안전)로 자른다.
 * @param {string} text
 * @param {number} [max=100]
 * @param {string} [suffix='…']
 */
export function truncate(text, max = 100, suffix = '…') {
  if (!text) return ''
  const chars = Array.from(String(text).trim())
  if (chars.length <= max) return chars.join('')
  return chars.slice(0, Math.max(0, max)).join('').trimEnd() + suffix
}

const numberFormatter = new Intl.NumberFormat('ko-KR')
const compactFormatter = new Intl.NumberFormat('ko-KR', {
  notation: 'compact',
  maximumFractionDigits: 1,
})

/**
 * @param {number|string|null|undefined} value
 * @param {{compact?:boolean}} [options] compact: 1.2천, 3.4만
 */
export function formatNumber(value, { compact = false } = {}) {
  const n = Number(value)
  if (value === null || value === undefined || value === '' || !Number.isFinite(n)) return '0'
  return compact && Math.abs(n) >= 1000 ? compactFormatter.format(n) : numberFormatter.format(n)
}

/**
 * 별점 평균 표시. 값이 없으면 '-'.
 * @param {number|null|undefined} value
 */
export function formatRating(value) {
  const n = Number(value)
  if (value === null || value === undefined || !Number.isFinite(n) || n <= 0) return '-'
  return n.toFixed(1)
}

/**
 * BookList 의 표시용 별점(5점 만점). 사용자 별점이 있으면 rating_avg, 없으면 알라딘 평점(0~10)/2.
 * @param {{rating_avg?:number|null, rating_count?:number, customer_review_rank?:number}} book
 * @returns {{value:number, count:number, source:'users'|'aladin'|null}}
 */
export function getDisplayRating(book) {
  if (book?.rating_count > 0 && book.rating_avg) {
    return { value: Number(book.rating_avg), count: book.rating_count, source: 'users' }
  }
  if (book?.customer_review_rank > 0) {
    return { value: book.customer_review_rank / 2, count: 0, source: 'aladin' }
  }
  return { value: 0, count: 0, source: null }
}
