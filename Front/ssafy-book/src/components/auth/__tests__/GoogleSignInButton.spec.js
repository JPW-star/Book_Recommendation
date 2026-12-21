import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import GoogleSignInButton from '@/components/auth/GoogleSignInButton.vue'
import { GOOGLE_DISABLED_MESSAGE } from '@/components/auth/formErrors'
import { loadGoogleClientId, resetGoogleSignInConfig } from '@/composables/useGoogleSignIn'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
let mock
let wrapper

/** window.google 을 가짜 GIS 로 바꾼다(스크립트를 로드하지 않는다). */
function fakeGis() {
  const id = {
    initialize: vi.fn(),
    renderButton: vi.fn((el) => {
      const button = document.createElement('div')
      button.setAttribute('data-gis-button', '')
      el.appendChild(button)
    }),
    cancel: vi.fn(),
  }
  window.google = { accounts: { id } }
  return id
}

async function setup() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
  await router.push('/signin')
  await router.isReady()
  const pinia = createPinia()
  setActivePinia(pinia)
  wrapper = mount(GoogleSignInButton, {
    global: { plugins: [router, pinia] },
    attachTo: document.body,
  })
  await flushPromises()
  return { router }
}

const configCalls = () => mock.calls.filter((c) => c.url === '/auth/config/')

beforeEach(() => {
  resetGoogleSignInConfig()
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
  wrapper = null
  delete window.google
  document.body.innerHTML = ''
})

describe('GoogleSignInButton — client id 는 서버 설정에서', () => {
  it('서버가 client id 를 주면 그 id 로 GIS 를 초기화하고 버튼을 그린다', async () => {
    const gis = fakeGis()
    mock = mockHttp((config) =>
      config.url === '/auth/config/' ? [200, { google_client_id: 'server-id-1' }] : [404, null],
    )
    await setup()

    expect(configCalls()).toHaveLength(1)
    // 인증 설정 요청에는 Bearer 를 붙이지 않는다(공개 엔드포인트).
    expect(configCalls()[0].skipAuthHeader).toBe(true)
    expect(gis.initialize).toHaveBeenCalledTimes(1)
    expect(gis.initialize.mock.calls[0][0].client_id).toBe('server-id-1')
    expect(wrapper.find('[data-gis-button]').exists()).toBe(true)
    expect(wrapper.text()).toContain('또는')
  })

  it('client id 가 null 이면 아무것도 그리지 않고 GIS 도 건드리지 않는다', async () => {
    const gis = fakeGis()
    mock = mockHttp(() => [200, { google_client_id: null }])
    await setup()

    expect(wrapper.find('.google').exists()).toBe(false)
    expect(gis.initialize).not.toHaveBeenCalled()
  })

  it('설정 요청이 실패하면 버튼을 그리지 않고, 다음에 다시 묻는다', async () => {
    fakeGis()
    mock = mockHttp(() => 'network')
    await setup()

    expect(wrapper.find('.google').exists()).toBe(false)
    await expect(loadGoogleClientId()).resolves.toBeNull()
    expect(configCalls()).toHaveLength(2)
  })

  it('설정은 한 번만 받아 와서 다른 화면에서도 재사용한다', async () => {
    fakeGis()
    mock = mockHttp(() => [200, { google_client_id: 'server-id-2' }])
    await setup()
    wrapper.unmount()
    await setup()

    expect(configCalls()).toHaveLength(1)
    expect(wrapper.find('[data-gis-button]').exists()).toBe(true)
  })

  it('503 google_login_disabled 면 버튼을 숨기고 안내 문구를 보여 주며, 다시 그리지 않는다', async () => {
    const gis = fakeGis()
    mock = mockHttp((config) => {
      if (config.url === '/auth/config/') return [200, { google_client_id: 'server-id-3' }]
      if (config.url === '/auth/google/') {
        return [
          503,
          { code: 'google_login_disabled', message: '구글 로그인이 설정되지 않았습니다.' },
        ]
      }
      return [404, null]
    })
    await setup()
    expect(wrapper.find('[data-gis-button]').exists()).toBe(true)

    // GIS 가 credential 을 넘겨준다.
    gis.initialize.mock.calls[0][0].callback({ credential: 'id-token' })
    await flushPromises()

    expect(JSON.parse(mock.calls.find((c) => c.url === '/auth/google/').data)).toEqual({
      credential: 'id-token',
    })
    expect(wrapper.find('[data-gis-button]').exists()).toBe(false)
    expect(wrapper.text()).toContain(GOOGLE_DISABLED_MESSAGE)
    expect(wrapper.find('[role="alert"]').exists()).toBe(false)

    // 같은 페이지에서 로그인 ↔ 가입 화면을 오가도 버튼을 다시 그리지 않는다.
    wrapper.unmount()
    await setup()
    expect(wrapper.find('.google').exists()).toBe(false)
    expect(configCalls()).toHaveLength(1)
  })

  it('그 밖의 실패(409 email_conflict)는 버튼을 두고 알림 상자에 보여 준다', async () => {
    const gis = fakeGis()
    mock = mockHttp((config) => {
      if (config.url === '/auth/config/') return [200, { google_client_id: 'server-id-4' }]
      return [409, { code: 'email_conflict', message: '이메일 충돌' }]
    })
    await setup()

    gis.initialize.mock.calls[0][0].callback({ credential: 'id-token' })
    await flushPromises()

    expect(wrapper.find('[data-gis-button]').exists()).toBe(true)
    expect(wrapper.find('[role="alert"]').text()).toContain('이미 같은 이메일로 가입된 계정')
  })
})
