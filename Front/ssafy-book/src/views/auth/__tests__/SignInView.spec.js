import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { resetGoogleSignInConfig } from '@/composables/useGoogleSignIn'
import { mockHttp } from '@/test/mockAdapter'
import SignInView from '@/views/auth/SignInView.vue'

const Stub = { render: () => null }
let mock
let wrapper

async function setup(handler) {
  mock = mockHttp((config) =>
    config.url === '/auth/config/' ? [200, { google_client_id: null }] : handler(config),
  )
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/signin', name: 'signin', component: SignInView },
      { path: '/signup', name: 'signup', component: Stub },
    ],
  })
  await router.push('/signin')
  await router.isReady()
  const pinia = createPinia()
  setActivePinia(pinia)
  wrapper = mount(SignInView, { global: { plugins: [router, pinia] }, attachTo: document.body })
  await flushPromises()
}

async function submit(values) {
  for (const [name, value] of Object.entries(values)) {
    await wrapper.find(`input[name="${name}"]`).setValue(value)
  }
  await wrapper.find('form').trigger('submit')
  await flushPromises()
}

beforeEach(() => {
  resetGoogleSignInConfig()
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
  document.body.innerHTML = ''
})

describe('SignInView — 실패 후 포커스', () => {
  it('아이디·비밀번호가 틀리면(폼 전체 에러만) 알림 상자로 포커스를 옮긴다', async () => {
    await setup(() => [
      401,
      { code: 'invalid_credentials', message: '아이디 또는 비밀번호가 올바르지 않습니다.' },
    ])
    wrapper.find('input[name="username"]').element.focus()

    await submit({ username: 'garden', password: 'wrong-pass' })

    const alert = wrapper.find('[role="alert"]')
    expect(alert.text()).toContain('아이디 또는 비밀번호가 올바르지 않습니다.')
    expect(alert.attributes('tabindex')).toBe('-1')
    expect(document.activeElement).toBe(alert.element)
    expect(wrapper.find('input[name="password"]').element.value).toBe('')
  })

  it('필드 에러가 있으면 알림 상자가 아니라 그 필드로 포커스를 옮긴다', async () => {
    await setup(() => [500, null])

    await submit({ username: 'garden' })

    expect(document.activeElement).toBe(wrapper.find('input[name="password"]').element)
  })

  it('서버 오류(필드 에러 없음)도 알림 상자로 포커스를 옮긴다', async () => {
    await setup(() => 'network')

    await submit({ username: 'garden', password: 'pw123456!' })

    const alert = wrapper.find('[data-form-alert]')
    expect(alert.text()).toContain('서버에 연결할 수 없습니다')
    expect(document.activeElement).toBe(alert.element)
  })
})
