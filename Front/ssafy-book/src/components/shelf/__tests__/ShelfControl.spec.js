import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import ShelfControl from '@/components/shelf/ShelfControl.vue'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
let mock
let pinia

async function mountControl({ loggedIn = true, initialEntry = null } = {}) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/books/:id', name: 'bookDetail', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
  await router.push('/books/7')
  if (loggedIn) {
    const auth = useAuthStore()
    auth.accessToken = 'token'
    auth.me = { id: 1, username: 'garden' }
  }
  const wrapper = mount(ShelfControl, {
    props: { bookId: 7, initialEntry },
    global: { plugins: [pinia, router] },
  })
  return { wrapper, router }
}

const statusButton = (wrapper, label) =>
  wrapper.findAll('[role="group"] button').find((b) => b.text().includes(label))

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => mock?.restore())

describe('ShelfControl', () => {
  it('상태 버튼을 누르면 즉시 눌린 상태가 되고 change 를 내보낸다', async () => {
    mock = mockHttp((config) => [200, { id: 3, ...JSON.parse(config.data) }])
    const { wrapper } = await mountControl()

    await statusButton(wrapper, '읽는 중').trigger('click')

    expect(statusButton(wrapper, '읽는 중').attributes('aria-pressed')).toBe('true')
    expect(wrapper.emitted('change')[0][0]).toMatchObject({ status: 'READING' })

    await flushPromises()
    expect(mock.calls).toHaveLength(1)
    expect(statusButton(wrapper, '읽는 중').attributes('aria-pressed')).toBe('true')
    // 읽는 중이면 날짜 입력이 나타난다
    expect(wrapper.find('input[type="date"]').exists()).toBe(true)
  })

  it('저장에 실패하면 원래 상태로 되돌리고 에러 토스트를 띄운다', async () => {
    mock = mockHttp(() => [500, { code: 'server_error', message: '저장하지 못했어요.' }])
    const initialEntry = {
      id: 3,
      status: 'WISH',
      rating: null,
      started_at: null,
      finished_at: null,
      updated_at: null,
    }
    const { wrapper } = await mountControl({ initialEntry })

    await statusButton(wrapper, '다 읽음').trigger('click')
    expect(statusButton(wrapper, '다 읽음').attributes('aria-pressed')).toBe('true')

    await flushPromises()
    expect(statusButton(wrapper, '다 읽음').attributes('aria-pressed')).toBe('false')
    expect(statusButton(wrapper, '읽고 싶은').attributes('aria-pressed')).toBe('true')
    expect(wrapper.emitted('change').at(-1)[0]).toEqual(initialEntry)

    const ui = useUiStore()
    expect(ui.toasts).toHaveLength(1)
    expect(ui.toasts[0]).toMatchObject({ type: 'error', message: '저장하지 못했어요.' })
  })

  it('로그인하지 않았으면 요청하지 않고 로그인 화면으로 보낸다', async () => {
    mock = mockHttp(() => [200, {}])
    const { wrapper, router } = await mountControl({ loggedIn: false })

    await statusButton(wrapper, '읽고 싶은').trigger('click')
    await flushPromises()

    expect(mock.calls).toHaveLength(0)
    expect(router.currentRoute.value.name).toBe('signin')
    expect(router.currentRoute.value.query.redirect).toBe('/books/7')
    expect(statusButton(wrapper, '읽고 싶은').attributes('aria-pressed')).toBe('false')
  })
})
