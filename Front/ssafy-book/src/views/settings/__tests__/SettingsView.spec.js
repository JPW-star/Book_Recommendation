import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { h } from 'vue'
import { RouterView, createMemoryHistory, createRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'
import SettingsView from '@/views/settings/SettingsView.vue'

const Stub = { render: () => h('div') }
const ME = {
  id: 1,
  username: 'garden',
  email: 'g@example.com',
  bio: '',
  favorite_categories: [],
  has_password: true,
}

let mock
let wrapper
let observers

/** IntersectionObserver 가짜 — 마지막으로 만든 관찰자의 콜백을 fire() 로 부른다. */
function stubIntersectionObserver() {
  observers = []
  vi.stubGlobal(
    'IntersectionObserver',
    class {
      constructor(callback) {
        this.callback = callback
        this.targets = []
        observers.push(this)
      }
      observe(el) {
        this.targets.push(el)
      }
      disconnect() {
        this.targets = []
      }
    },
  )
}

function fire(states) {
  const observer = observers.filter((o) => o.targets.length).at(-1)
  observer.callback(
    Object.entries(states).map(([id, isIntersecting]) => ({
      target: observer.targets.find((t) => t.id === id),
      isIntersecting,
    })),
  )
}

async function mountAt(path = '/settings') {
  mock = mockHttp((config) => (config.url === '/books/categories/' ? [200, []] : [404, null]))
  const pinia = createPinia()
  setActivePinia(pinia)
  const auth = useAuthStore()
  auth.accessToken = 'token'
  auth.me = ME
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/settings', name: 'settings', component: SettingsView },
      { path: '/users/:username', name: 'profile', component: Stub },
    ],
  })
  await router.push(path)
  await router.isReady()
  wrapper = mount(
    { render: () => h(RouterView) },
    { global: { plugins: [router, pinia] }, attachTo: document.body },
  )
  await flushPromises()
  return router
}

const navLink = (label) =>
  wrapper.findAll('.settings__nav-link').find((link) => link.text().includes(label))
const current = () =>
  wrapper
    .findAll('.settings__nav-link')
    .filter((link) => link.attributes('aria-current') === 'location')
    .map((link) => link.text())

beforeEach(() => {
  document.body.innerHTML = ''
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
  vi.useRealTimers()
})

describe('SettingsView — 사이드 메뉴 현재 위치', () => {
  it('스크롤을 따라 현재 섹션을 표시한다', async () => {
    stubIntersectionObserver()
    await mountAt()
    expect(current()).toEqual(['프로필'])

    fire({ 'settings-profile': false, 'settings-password': true })
    await flushPromises()
    expect(current()).toEqual(['비밀번호'])

    fire({ 'settings-password': false, 'settings-account': true })
    await flushPromises()
    expect(current()).toEqual(['회원 탈퇴'])
  })

  it('메뉴를 누르면 바로 그 항목이 현재가 되고 섹션으로 포커스를 옮긴다', async () => {
    stubIntersectionObserver()
    const router = await mountAt()

    await navLink('회원 탈퇴').trigger('click')
    await flushPromises()

    expect(current()).toEqual(['회원 탈퇴'])
    expect(router.currentRoute.value.hash).toBe('#settings-account')
    expect(document.activeElement?.id).toBe('settings-account')

    // 스크롤이 지나가는 중의 섹션으로 되돌아가지 않는다.
    fire({ 'settings-profile': false, 'settings-password': true })
    await flushPromises()
    expect(current()).toEqual(['회원 탈퇴'])
  })

  it('해시로 들어오면 그 섹션이 현재다(IntersectionObserver 없이도)', async () => {
    vi.stubGlobal('IntersectionObserver', undefined)
    await mountAt('/settings#settings-password')
    expect(current()).toEqual(['비밀번호'])

    await navLink('프로필').trigger('click')
    await flushPromises()
    expect(current()).toEqual(['프로필'])
  })
})
