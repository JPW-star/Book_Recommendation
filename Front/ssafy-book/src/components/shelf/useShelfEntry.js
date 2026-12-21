import { getCurrentScope, onScopeDispose, ref, shallowRef, toValue } from 'vue'

import { normalizeError } from '@/api/http'
import { removeShelfEntry, upsertShelfEntry } from '@/api/shelf'
import { SHELF_STATUS } from '@/utils/constants'

/** 별점은 방향키로 여러 번 바뀔 수 있어 잠깐 모아서 저장한다. */
export const RATING_SAVE_DELAY = 400
/** 날짜 입력은 키보드로 숫자를 칠 때마다 바뀌므로 조금 더 기다린다. */
export const DATE_SAVE_DELAY = 700

/** 서울 기준 오늘 'YYYY-MM-DD' */
export function todayInSeoul(now = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Seoul',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(now)
}

/** ShelfOut → PUT /books/{id}/shelf/ 요청 body. entry 가 없으면 null(=삭제). */
export function toShelfPayload(entry) {
  if (!entry) return null
  return {
    status: entry.status,
    rating: entry.rating ?? null,
    started_at: entry.started_at || null,
    finished_at: entry.finished_at || null,
  }
}

const samePayload = (a, b) =>
  JSON.stringify(toShelfPayload(a)) === JSON.stringify(toShelfPayload(b))

const EMPTY = Object.freeze({
  id: null,
  status: null,
  rating: null,
  started_at: null,
  finished_at: null,
  updated_at: null,
})

/**
 * 상태 전환 규칙(화면 표시용 낙관적 값). 서버도 READ 에 finished_at 이 없으면 오늘을 넣는다(명세 §4.4).
 * - WISH: 날짜를 비운다.
 * - READING: 다 읽은 날을 비우고, 시작일이 없으면 오늘.
 * - READ: 다 읽은 날이 없으면 오늘.
 */
export function withStatus(entry, status, today = todayInSeoul()) {
  const next = { ...(entry ?? EMPTY), status }
  if (status === SHELF_STATUS.WISH.value) {
    next.started_at = null
    next.finished_at = null
  } else if (status === SHELF_STATUS.READING.value) {
    next.finished_at = null
    next.started_at = next.started_at || today
  } else if (status === SHELF_STATUS.READ.value) {
    next.finished_at = next.finished_at || today
  }
  return next
}

/**
 * 내 서재 항목 하나(ShelfOut)를 낙관적으로 갱신한다.
 *
 * - entry: 화면에 보이는 값(사용자가 고른 즉시 바뀐다). confirmed: 서버가 마지막으로 확인한 값.
 * - 요청은 한 번에 하나만 보낸다. 보내는 중에 또 바뀌면 끝난 뒤 '가장 최신 값'을 한 번 더 보낸다(latest wins).
 * - 실패하면 entry 를 confirmed 로 되돌리고(rollback) onError 를 부른다.
 * - 별점·날짜 변경은 잠깐 모아서(debounce) 저장한다. 컴포넌트가 사라질 때 대기 중인 저장은 바로 보낸다.
 *
 * @param {import('vue').MaybeRefOrGetter<number>} bookId
 * @param {object|null} initial  BookDetail.my_shelf
 * @param {{onError?:(e:import('@/api/http').ApiError)=>void, onSaved?:(entry:object|null)=>void}} [options]
 */
export function useShelfEntry(bookId, initial = null, { onError, onSaved } = {}) {
  const entry = shallowRef(initial ?? null)
  const confirmed = shallowRef(initial ?? null)
  const saving = ref(false)
  const error = shallowRef(null)

  let timer = null
  let running = null
  let dirty = false

  async function run() {
    saving.value = true
    error.value = null
    try {
      do {
        dirty = false
        const target = entry.value
        if (samePayload(target, confirmed.value)) {
          // 결과적으로 바뀐 게 없으면(예: 바꿨다가 되돌림) 요청하지 않는다.
          if (!dirty) entry.value = confirmed.value
          continue
        }
        const id = toValue(bookId)
        let result = null
        if (target) {
          result = await upsertShelfEntry(id, toShelfPayload(target))
        } else {
          try {
            await removeShelfEntry(id)
          } catch (e) {
            // 이미 없는 항목이면 지운 것과 같다.
            if (normalizeError(e).status !== 404) throw e
          }
        }
        confirmed.value = result
        if (!dirty) entry.value = result
        onSaved?.(result)
      } while (dirty)
    } catch (e) {
      const normalized = normalizeError(e)
      dirty = false
      entry.value = confirmed.value
      error.value = normalized
      onError?.(normalized)
    } finally {
      saving.value = false
    }
  }

  /** 지금 화면 값을 서버에 반영한다. 이미 보내는 중이면 끝난 뒤 이어서 보낸다. */
  function sync() {
    clearTimeout(timer)
    timer = null
    if (running) {
      dirty = true
      return running
    }
    const current = run()
    running = current
    current.finally(() => {
      if (running === current) running = null
    })
    return current
  }

  function schedule(delay) {
    clearTimeout(timer)
    timer = null
    if (!delay) return sync()
    timer = setTimeout(sync, delay)
    return undefined
  }

  /** @param {'WISH'|'READING'|'READ'} status */
  function setStatus(status) {
    if (entry.value?.status === status) return Promise.resolve()
    entry.value = withStatus(entry.value, status)
    return schedule(0)
  }

  /** @param {number|null} rating  서재에 없으면 '다 읽음'으로 담는다. */
  function setRating(rating) {
    const value = rating ? Math.min(Math.max(Math.round(rating), 1), 5) : null
    if (!entry.value) {
      if (!value) return undefined
      entry.value = { ...withStatus(null, SHELF_STATUS.READ.value), rating: value }
    } else {
      if ((entry.value.rating ?? null) === value) return undefined
      entry.value = { ...entry.value, rating: value }
    }
    return schedule(RATING_SAVE_DELAY)
  }

  /** @param {{started_at?:string|null, finished_at?:string|null}} dates */
  function setDates(dates) {
    if (!entry.value) return undefined
    const next = { ...entry.value }
    if ('started_at' in dates) next.started_at = dates.started_at || null
    if ('finished_at' in dates) next.finished_at = dates.finished_at || null
    entry.value = next
    return schedule(DATE_SAVE_DELAY)
  }

  function remove() {
    if (!entry.value) return Promise.resolve()
    entry.value = null
    return schedule(0)
  }

  /** 대기 중인 저장을 바로 보내고 끝날 때까지 기다린다. */
  function flush() {
    if (timer) return sync()
    return running ?? Promise.resolve()
  }

  if (getCurrentScope()) {
    onScopeDispose(() => {
      if (timer) sync()
    })
  }

  return { entry, confirmed, saving, error, setStatus, setRating, setDates, remove, flush }
}
