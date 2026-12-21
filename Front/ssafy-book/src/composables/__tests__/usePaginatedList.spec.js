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
})
