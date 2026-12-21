import { getCurrentScope, onScopeDispose, ref, shallowRef, toValue } from 'vue'

import { normalizeError } from '@/api/http'
import { removeShelfEntry, upsertShelfEntry } from '@/api/shelf'
import { SHELF_STATUS } from '@/utils/constants'

/** 별점은 방향키로 여러 번 바뀔 수 있어 잠깐 모아서 저장한다. */
export const RATING_SAVE_DELAY = 400
/** 날짜 입력은 키보드로 숫자를 칠 때마다 바뀌므로 조금 더 기다린다. */
export const DATE_SAVE_DELAY = 700

/** status 말고 PUT 에 실을 수 있는 필드 */
export const SHELF_FIELDS = Object.freeze(['rating', 'started_at', 'finished_at'])

/** 서울 기준 오늘 'YYYY-MM-DD' */
export function todayInSeoul(now = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Seoul',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(now)
}

/**
 * ShelfOut → PUT /books/{id}/shelf/ 요청 body. entry 가 없으면 null(=삭제).
 *
 * 서버는 **보내지 않은 필드는 저장된 값을 유지**하고 null 은 지운다(명세 §8.1). 그래서 status 와
 * 사용자가 실제로 바꾼 필드(fields)만 싣는다. WISH 는 finished_at 을 보내면 400 이고 서버가 알아서 지우므로 뺀다.
 *
 * @param {object|null} entry
 * @param {Iterable<string>} [fields]  실을 필드(기본: 모두)
 */
export function toShelfPayload(entry, fields = SHELF_FIELDS) {
  if (!entry) return null
  const payload = { status: entry.status }
  for (const field of fields) {
    if (!SHELF_FIELDS.includes(field)) continue
    if (field === 'finished_at' && entry.status === SHELF_STATUS.WISH.value) continue
    payload[field] = field === 'rating' ? (entry.rating ?? null) : entry[field] || null
  }
  return payload
}

/** payload 의 모든 값이 서버 값(confirmed)과 같으면 보낼 필요가 없다. */
function matchesConfirmed(payload, confirmed) {
  if (!payload || !confirmed) return false
  return Object.entries(payload).every(([key, value]) => (confirmed[key] ?? null) === value)
}

const EMPTY = Object.freeze({
  id: null,
  status: null,
  rating: null,
  started_at: null,
  finished_at: null,
  updated_at: null,
})

/**
 * 상태를 바꿨을 때 화면에 먼저 보일 값(낙관적). 서버 규칙(명세 §8.1)을 그대로 흉내 낸다 — 날짜는 보내지 않는다.
 * - WISH: 서버가 다 읽은 날을 지운다. 시작한 날·별점은 유지.
 * - READING: 날짜를 그대로 둔다(다 읽음 → 읽는 중은 다시 읽기라 다 읽은 날도 유지).
 * - READ: 다 읽은 날이 없으면 서버가 오늘을 넣는다.
 */
export function withStatus(entry, status, today = todayInSeoul()) {
  const next = { ...(entry ?? EMPTY), status }
  if (status === SHELF_STATUS.WISH.value) {
    next.finished_at = null
  } else if (status === SHELF_STATUS.READ.value) {
    next.finished_at = next.finished_at || today
  }
  return next
}

/**
 * 내 서재 항목 하나(ShelfOut)를 낙관적으로 갱신한다.
 *
 * - entry: 화면에 보이는 값(사용자가 고른 즉시 바뀐다). confirmed: 서버가 마지막으로 확인한 값.
 * - 요청에는 status 와 사용자가 바꾼 필드만 싣는다(보내지 않은 필드는 서버가 유지). 상태만 바꾸면
 *   `{status}` 만 간다 — 다른 탭·기기에서 바꾼 날짜·별점을 낡은 화면 값으로 덮지 않는다.
 *   새로 담을 때 '읽는 중'이면 시작한 날을 오늘로 채워 함께 보낸다(지울 값이 없다).
 *   지웠다가(아직 DELETE 전) 다시 담으면 새 항목처럼 모든 필드를 보낸다.
 * - 응답(ShelfOut)이 오면 화면을 서버 값으로 맞춘다.
 * - 요청은 한 번에 하나만 보낸다. 보내는 중에 또 바뀌면 끝난 뒤 그 변경만 한 번 더 보낸다(latest wins).
 * - 실패하면 entry 를 confirmed 로 되돌리고(rollback) onError 를 부른다.
 * - 별점·날짜 변경은 잠깐 모아서(debounce) 저장한다. 컴포넌트가 사라지거나 탭이 숨겨지거나 닫힐 때
 *   (visibilitychange=hidden, pagehide) 대기 중인 저장을 바로 보낸다(닫히는 중이면 fetch keepalive, 최선 노력).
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
  /** 마지막으로 보낸 뒤 사용자가 바꾼 필드 */
  let touched = new Set()
  /** 지웠다가 다시 담아서 모든 필드를 보내야 하는지 */
  let replaceAll = false
  /** 다음 요청을 fetch keepalive 로 보낼지(탭을 닫는 중) */
  let keepaliveNext = false

  function touch(...fields) {
    fields.forEach((field) => touched.add(field))
  }

  async function run() {
    saving.value = true
    error.value = null
    try {
      do {
        dirty = false
        const target = entry.value
        const fields = replaceAll ? SHELF_FIELDS : [...touched]
        touched = new Set()
        replaceAll = false
        const keepalive = keepaliveNext
        keepaliveNext = false

        const id = toValue(bookId)
        let result = null
        if (target) {
          const payload = toShelfPayload(target, fields)
          if (matchesConfirmed(payload, confirmed.value)) {
            // 결과적으로 바뀐 게 없으면(예: 바꿨다가 되돌림) 요청하지 않는다.
            if (!dirty) entry.value = confirmed.value
            continue
          }
          result = await upsertShelfEntry(id, payload, { keepalive })
        } else {
          if (!confirmed.value) {
            if (!dirty) entry.value = null
            continue
          }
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
      touched = new Set()
      replaceAll = false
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

  /** 비어 있던 항목을 새로 만들 때: 서버에 아직 옛 항목이 남아 있으면(지우기 전) 모든 필드를 보낸다. */
  function startFresh() {
    if (confirmed.value) replaceAll = true
  }

  /** @param {'WISH'|'READING'|'READ'} status */
  function setStatus(status) {
    if (entry.value?.status === status) return Promise.resolve()
    if (!entry.value) {
      startFresh()
      const next = withStatus(null, status)
      if (status === SHELF_STATUS.READING.value) {
        next.started_at = todayInSeoul()
        touch('started_at')
      }
      entry.value = next
    } else {
      entry.value = withStatus(entry.value, status)
    }
    return schedule(0)
  }

  /** @param {number|null} rating  서재에 없으면 '다 읽음'으로 담는다. */
  function setRating(rating) {
    const value = rating ? Math.min(Math.max(Math.round(rating), 1), 5) : null
    if (!entry.value) {
      if (!value) return undefined
      startFresh()
      entry.value = { ...withStatus(null, SHELF_STATUS.READ.value), rating: value }
    } else {
      if ((entry.value.rating ?? null) === value) return undefined
      entry.value = { ...entry.value, rating: value }
    }
    touch('rating')
    return schedule(RATING_SAVE_DELAY)
  }

  /** @param {{started_at?:string|null, finished_at?:string|null}} dates  바뀐 날짜만 보낸다. */
  function setDates(dates) {
    if (!entry.value) return undefined
    const next = { ...entry.value }
    let changed = false
    for (const field of ['started_at', 'finished_at']) {
      if (!(field in dates)) continue
      const value = dates[field] || null
      if ((next[field] || null) === value) continue
      next[field] = value
      touch(field)
      changed = true
    }
    if (!changed) return undefined
    entry.value = next
    return schedule(DATE_SAVE_DELAY)
  }

  function remove() {
    if (!entry.value) return Promise.resolve()
    entry.value = null
    touched = new Set()
    replaceAll = false
    return schedule(0)
  }

  /** 대기 중인 저장을 바로 보내고 끝날 때까지 기다린다. */
  function flush() {
    if (timer) return sync()
    return running ?? Promise.resolve()
  }

  /** 탭이 숨겨지거나 닫힐 때: 대기 중인 저장을 keepalive 로 바로 보낸다(최선 노력). */
  function flushOnHide() {
    if (!timer) return
    keepaliveNext = true
    sync()
  }

  function onVisibilityChange() {
    if (document.visibilityState === 'hidden') flushOnHide()
  }

  if (getCurrentScope()) {
    const hasDom = typeof window !== 'undefined' && typeof document !== 'undefined'
    if (hasDom) {
      window.addEventListener('pagehide', flushOnHide)
      document.addEventListener('visibilitychange', onVisibilityChange)
    }
    onScopeDispose(() => {
      if (hasDom) {
        window.removeEventListener('pagehide', flushOnHide)
        document.removeEventListener('visibilitychange', onVisibilityChange)
      }
      if (timer) sync()
    })
  }

  return { entry, confirmed, saving, error, setStatus, setRating, setDates, remove, flush }
}
