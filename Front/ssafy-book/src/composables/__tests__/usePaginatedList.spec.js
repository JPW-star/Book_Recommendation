import { describe, expect, it, vi } from 'vitest'
import { effectScope, nextTick, ref } from 'vue'

import { usePaginatedList } from '@/composables/usePaginatedList'
import { tick } from '@/test/mockAdapter'

function page(results, next) {
  return { count: 5, next: next ? 'next-url' : null, previous: null, results }
}

function run(fn) {
  const scope = effectScope()
  const result = scope.run(fn)
  return { ...result, stop: () => scope.stop() }
}

describe('usePaginatedList', () => {
  it('append 모드: loadMore 가 다음 페이지를 이어 붙이고 next 가 없으면 멈춘다', async () => {
    const fetcher = vi.fn(async ({ page: p }) =>
      p === 1 ? page([1, 2, 3], true) : page([4, 5], false),
    )
    const list = run(() => usePaginatedList(fetcher, { pageSize: 3 }))
    await tick()

    expect(list.items.value).toEqual([1, 2, 3])
    expect(list.hasMore.value).toBe(true)

    await list.loadMore()
    expect(list.items.value).toEqual([1, 2, 3, 4, 5])
    expect(list.hasMore.value).toBe(false)

    await list.loadMore()
    expect(fetcher).toHaveBeenCalledTimes(2)
    expect(fetcher.mock.calls[1][0]).toMatchObject({ page: 2, page_size: 3 })
    list.stop()
  })

  it('params 가 바뀌면 1페이지부터 다시 불러온다', async () => {
    const search = ref('a')
    const fetcher = vi.fn(async (params) => page([params.search], false))
    const list = run(() => usePaginatedList(fetcher, { params: () => ({ search: search.value }) }))
    await tick()

    search.value = 'b'
    await nextTick()
    await tick()

    expect(list.items.value).toEqual(['b'])
    expect(fetcher.mock.calls.at(-1)[0]).toMatchObject({ search: 'b', page: 1 })
    list.stop()
  })

  it('replace 모드: goTo 가 해당 페이지로 바꾼다', async () => {
    const fetcher = vi.fn(async ({ page: p }) => ({
      count: 45,
      next: p < 3 ? 'n' : null,
      results: [`p${p}`],
    }))
    const list = run(() => usePaginatedList(fetcher, { mode: 'replace' }))
    await tick()
    expect(list.totalPages.value).toBe(3)

    await list.goTo(3)
    expect(list.items.value).toEqual(['p3'])
    expect(list.page.value).toBe(3)
    list.stop()
  })

  it('에러는 정규화해서 error 에 담고 loadMore 를 멈춘다', async () => {
    const fetcher = vi.fn(async () => {
      throw { response: { status: 500, data: { code: 'server_error', message: '오류' } } }
    })
    const list = run(() => usePaginatedList(fetcher))
    await tick()

    expect(list.error.value).toMatchObject({ status: 500, code: 'server_error' })
    await list.loadMore()
    expect(fetcher).toHaveBeenCalledTimes(1)
    list.stop()
  })

  it('append 할 때 이미 받은 id 는 다시 붙이지 않는다(먼저 온 것을 남긴다)', async () => {
    const a = { id: 1, v: 'first' }
    const fetcher = vi.fn(async ({ page: p }) =>
      p === 1
        ? page([a, { id: 2 }, { id: 3 }], true)
        : // 그 사이 새 글이 앞에 생겨 3 이 다음 페이지로 밀려 왔다. 같은 페이지 안의 중복도 걸러 낸다.
          page([{ id: 3, v: 'dup' }, { id: 4 }, { id: 4 }], false),
    )
    const list = run(() => usePaginatedList(fetcher, { pageSize: 3 }))
    await tick()

    await list.loadMore()

    expect(list.items.value.map((i) => i.id)).toEqual([1, 2, 3, 4])
    expect(list.items.value[0]).toBe(a)
    expect(list.items.value[2].v).toBeUndefined()
    list.stop()
  })

  it('id 가 없는 항목은 중복 검사하지 않는다', async () => {
    const fetcher = vi.fn(async () => page(['a', 'a'], false))
    const list = run(() => usePaginatedList(fetcher))
    await tick()
    expect(list.items.value).toEqual(['a', 'a'])
    list.stop()
  })

  describe('removeItem 뒤 loadMore 는 당겨진 페이지를 보정한다', () => {
    /** 서버 흉내: ids 를 pageSize 씩 나눠 준다. 지운 항목은 서버에서도 빠진다. */
    function server(total, pageSize) {
      const ids = Array.from({ length: total }, (_, i) => i + 1)
      const fetcher = vi.fn(async ({ page: p }) => {
        const start = (p - 1) * pageSize
        const results = ids.slice(start, start + pageSize).map((id) => ({ id }))
        if (!results.length && p > 1) throw { response: { status: 404, data: {} } }
        return { count: ids.length, next: start + pageSize < ids.length ? 'n' : null, results }
      })
      const remove = (id) => ids.splice(ids.indexOf(id), 1)
      return { fetcher, remove }
    }

    it('한 개를 지우면 그 페이지를 다시 받아 빠질 뻔한 항목을 채우고 다음 페이지로 이어 간다', async () => {
      const { fetcher, remove } = server(10, 3)
      const list = run(() => usePaginatedList(fetcher, { pageSize: 3 }))
      await tick()
      await list.loadMore() // 1..6

      remove(2)
      list.removeItem((item) => item.id === 2)
      await list.loadMore()

      expect(list.items.value.map((i) => i.id)).toEqual([1, 3, 4, 5, 6, 7, 8, 9, 10])
      expect(fetcher.mock.calls.map((c) => c[0].page)).toEqual([1, 2, 2, 3])
      expect(list.hasMore.value).toBe(false)
      list.stop()
    })

    it('한 페이지보다 많이 지워도 항목을 건너뛰지 않는다', async () => {
      const { fetcher, remove } = server(12, 3)
      const list = run(() => usePaginatedList(fetcher, { pageSize: 3 }))
      await tick()
      await list.loadMore() // 1..6

      for (const id of [1, 2, 3, 4]) {
        remove(id)
        list.removeItem((item) => item.id === id)
      }
      expect(list.count.value).toBe(8)
      await list.loadMore()

      // 서버: [5,6,7] [8,9,10] [11,12] → 1페이지부터 다시 받아 7 을 채우고 2페이지까지
      expect(list.items.value.map((i) => i.id)).toEqual([5, 6, 7, 8, 9, 10])
      expect(list.hasMore.value).toBe(true)
      await list.loadMore()
      expect(list.items.value.map((i) => i.id)).toEqual([5, 6, 7, 8, 9, 10, 11, 12])
      list.stop()
    })

    it('모두 지워서 비었어도 다음 페이지가 있으면 isEmpty 가 아니다', async () => {
      const { fetcher, remove } = server(5, 2)
      const list = run(() => usePaginatedList(fetcher, { pageSize: 2 }))
      await tick()

      for (const id of [1, 2]) {
        remove(id)
        list.removeItem((item) => item.id === id)
      }
      expect(list.items.value).toEqual([])
      expect(list.isEmpty.value).toBe(false)

      await list.loadMore()
      expect(list.items.value.map((i) => i.id)).toEqual([3, 4, 5])
      list.stop()
    })
  })
})
