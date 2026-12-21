import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { resetGoogleSignInConfig } from '@/composables/useGoogleSignIn'
import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'
import SignUpView from '@/views/auth/SignUpView.vue'

const Stub = { render: () => null }
let mock
let wrapper

/** 구글 로그인은 꺼져 있다(GET /auth/config/ → client id null). 나머지는 handler 가 답한다. */
function server(handler) {
  mock = mockHttp((config) =>
    config.url === '/auth/config/' ? [200, { google_client_id: null }] : handler(config),
  )
}

/** 인증 설정 조회를 뺀 요청들 */
const apiCalls = () => mock.calls.filter((c) => c.url !== '/auth/config/')

async function setup(path = '/signup?redirect=/ai') {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/ai', name: 'ai', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
      { path: '/signup', name: 'signup', component: SignUpView },
    ],
  })
  await router.push(path)
  await router.isReady()
  const pinia = createPinia()
  setActivePinia(pinia)
  wrapper = mount(SignUpView, { global: { plugins: [router, pinia] }, attachTo: document.body })
  return { router }
}

async function fill(values) {
  for (const [name, value] of Object.entries(values)) {
    await wrapper.find(`input[name="${name}"]`).setValue(value)
  }
}

const VALID = {
  username: 'garden',
  email: 'g@example.com',
  password1: 'pw123456!',
  password2: 'pw123456!',
}

beforeEach(() => {
  resetGoogleSignInConfig()
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
  document.body.innerHTML = ''
})

describe('SignUpView', () => {
  it('비밀번호가 다르면 요청하지 않고 필드 에러를 보여 준다', async () => {
    server(() => [201, {}])
    await setup()
    await fill({ ...VALID, password2: 'other1234!' })
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(apiCalls()).toHaveLength(0)
    const confirm = wrapper.find('input[name="password2"]')
    expect(confirm.attributes('aria-invalid')).toBe('true')
    expect(wrapper.text()).toContain('비밀번호가 서로 달라요.')
  })

  it('서버 400 필드 에러를 각 필드에, non_field_errors 는 폼 알림에 보여 준다', async () => {
    server(() => [
      400,
      {
        code: 'validation_error',
        message: '입력값을 확인해 주세요.',
        details: {
          username: ['이미 사용 중인 아이디예요.'],
          email: ['이미 가입된 이메일이에요.'],
          non_field_errors: ['잠시 후 다시 시도해 주세요.'],
        },
      },
    ])
    await setup()
    await fill(VALID)
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(apiCalls()[0].url).toBe('/auth/register/')
    expect(wrapper.text()).toContain('이미 사용 중인 아이디예요.')
    expect(wrapper.text()).toContain('이미 가입된 이메일이에요.')
    expect(wrapper.find('[role="alert"].form-alert').text()).toContain(
      '잠시 후 다시 시도해 주세요.',
    )

    // 고치면 그 필드의 에러가 사라진다
    await wrapper.find('input[name="username"]').setValue('garden2')
    expect(wrapper.text()).not.toContain('이미 사용 중인 아이디예요.')
    expect(wrapper.text()).toContain('이미 가입된 이메일이에요.')
  })

  it('가입에 성공하면 세션을 채우고 redirect 로 이동한다', async () => {
    const me = { id: 1, username: 'garden', email: 'g@example.com' }
    server(() => [201, { access: 'tok', user: me }])
    const { router } = await setup()
    await fill(VALID)
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(JSON.parse(apiCalls()[0].data)).toEqual(VALID)
    expect(useAuthStore().isLoggedIn).toBe(true)
    expect(router.currentRoute.value.fullPath).toBe('/ai')
  })
})
