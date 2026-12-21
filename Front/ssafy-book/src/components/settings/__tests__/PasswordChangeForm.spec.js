import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import PasswordChangeForm from '@/components/settings/PasswordChangeForm.vue'
import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'

let mock
let wrapper

function setup(reply) {
  mock = mockHttp(reply)
  const pinia = createPinia()
  setActivePinia(pinia)
  const auth = useAuthStore()
  auth.accessToken = 'token'
  auth.me = { id: 1, username: 'garden', has_password: true }
  wrapper = mount(PasswordChangeForm, { global: { plugins: [pinia] }, attachTo: document.body })
}

async function submit() {
  await wrapper.find('input[name="old_password"]').setValue('old-pass-1!')
  await wrapper.find('input[name="new_password1"]').setValue('new-pass-1!')
  await wrapper.find('input[name="new_password2"]').setValue('new-pass-1!')
  await wrapper.find('form').trigger('submit')
  await flushPromises()
}

beforeEach(() => {
  document.body.innerHTML = ''
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
})

describe('PasswordChangeForm — 실패 후 포커스', () => {
  it('폼 전체 에러만 있으면 알림 상자로 포커스를 옮긴다', async () => {
    setup(() => [429, { code: 'throttled', message: '요청이 너무 많습니다.' }])

    await submit()

    const alert = wrapper.find('[role="alert"][data-form-alert]')
    expect(alert.text()).toContain('요청이 너무 많습니다.')
    expect(document.activeElement).toBe(alert.element)
  })

  it('필드 에러가 있으면 그 필드로 포커스를 옮긴다', async () => {
    setup(() => [
      400,
      {
        code: 'validation_error',
        message: '입력값을 확인해 주세요.',
        details: { old_password: ['현재 비밀번호가 올바르지 않습니다.'] },
      },
    ])

    await submit()

    expect(document.activeElement).toBe(wrapper.find('input[name="old_password"]').element)
    expect(wrapper.find('[data-form-alert]').exists()).toBe(false)
  })
})
