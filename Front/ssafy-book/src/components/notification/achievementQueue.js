/**
 * 축하 모달 대기열. 읽지 않은 LEVEL_UP · BADGE_ACQUIRED 알림을 찾아 오래된 것부터 하나씩 보여 준다.
 * 네트워크·스토어와 분리된 순수 로직이라 테스트에서 fetchUnread/markRead 를 가짜로 넘긴다.
 *
 * - check(): 읽지 않은 알림을 불러와(fetchAllUnread: 여러 페이지) 아직 본 적 없는 축하 알림을 대기열 뒤에 넣는다.
 *   진행 중에 다시 불리면 끝난 뒤 한 번 더 확인한다(요청이 겹치지 않는다).
 * - acknowledge(): 맨 앞 항목을 읽음 처리하고 다음으로 넘어간다('확인').
 * - dismiss(): 읽음 처리 없이 닫는다(알림 센터에는 안 읽음으로 남고, 이번 세션에서는 다시 띄우지 않는다).
 */
import { computed, shallowRef } from 'vue'

import { ACHIEVEMENT_TYPES } from './notificationMeta'

const byOldest = (a, b) =>
  new Date(a.created_at).getTime() - new Date(b.created_at).getTime() || (a.id ?? 0) - (b.id ?? 0)

/** 한 번에 받는 읽지 않은 알림 수(서버 최대 100) */
export const UNREAD_PAGE_SIZE = 100
/** 읽지 않은 알림을 훑는 최대 페이지 수(최대 500개) */
export const UNREAD_MAX_PAGES = 5

/**
 * 읽지 않은 알림을 `next` 가 없을 때까지(최대 maxPages 페이지) 모은다.
 * 알림 API 에 type 필터가 없어서, 첫 페이지만 보면 그 뒤에 있는 축하 알림을 놓친다.
 * 중간 페이지가 실패하면(예: 그 사이 읽음 처리로 페이지가 줄어 404) 그때까지 모은 것을 돌려주고,
 * 첫 페이지부터 실패하면 reject 한다. 페이지가 밀려 같은 알림이 두 번 오면 하나만 남긴다.
 *
 * @param {(params:{unread:true, page:number, page_size:number}) => Promise<{next?:string|null, results?:object[]}>} listPage
 * @param {{pageSize?:number, maxPages?:number}} [options]
 * @returns {Promise<object[]>}
 */
export async function fetchAllUnread(
  listPage,
  { pageSize = UNREAD_PAGE_SIZE, maxPages = UNREAD_MAX_PAGES } = {},
) {
  const collected = []
  const ids = new Set()
  for (let page = 1; page <= maxPages; page += 1) {
    let data
    try {
      data = await listPage({ unread: true, page, page_size: pageSize })
    } catch (error) {
      if (page === 1) throw error
      break
    }
    for (const item of data?.results ?? []) {
      if (!item || ids.has(item.id)) continue
      ids.add(item.id)
      collected.push(item)
    }
    if (!data?.next) break
  }
  return collected
}

/**
 * @param {{
 *   fetchUnread: () => Promise<object[]>,
 *   markRead: (notification:object) => Promise<unknown>,
 *   types?: readonly string[],
 * }} options
 */
export function createAchievementQueue({ fetchUnread, markRead, types = ACHIEVEMENT_TYPES }) {
  /** @type {import('vue').ShallowRef<object[]>} */
  const queue = shallowRef([])
  const seen = new Set()
  let running = null
  let again = false

  const current = computed(() => queue.value[0] ?? null)

  async function collect() {
    let items
    try {
      items = (await fetchUnread()) ?? []
    } catch {
      return // 다음 확인 때 다시 시도한다.
    }
    const fresh = []
    for (const n of items) {
      if (!n || !types.includes(n.type) || n.is_read || seen.has(n.id)) continue
      seen.add(n.id)
      fresh.push(n)
    }
    fresh.sort(byOldest)
    if (fresh.length) queue.value = [...queue.value, ...fresh]
  }

  function check() {
    if (running) {
      again = true
      return running
    }
    running = (async () => {
      do {
        again = false
        await collect()
      } while (again)
    })().finally(() => {
      running = null
    })
    return running
  }

  async function acknowledge() {
    const head = queue.value[0]
    if (!head) return
    queue.value = queue.value.slice(1)
    try {
      await markRead(head)
    } catch {
      // 읽음 처리에 실패해도 알림 센터에서 다시 읽을 수 있다.
    }
  }

  function dismiss() {
    if (queue.value.length) queue.value = queue.value.slice(1)
  }

  function reset() {
    queue.value = []
    seen.clear()
  }

  return { queue, current, check, acknowledge, dismiss, reset }
}
