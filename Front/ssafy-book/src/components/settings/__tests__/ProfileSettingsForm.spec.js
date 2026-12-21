import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'
import ProfileSettingsForm from '@/components/settings/ProfileSettingsForm.vue'

const CATEGORIES = [
  { id: 1, name: '소설', slug: 'novel', book_count: 3 },
  { id: 2, name: '에세이', slug: 'essay', book_count: 2 },
]
const ME = {
  id: 1,
  username: 'garden',
  email: 'g@example.com',
  bio: '',
  favorite_categories: [CATEGORIES[0]],
  has_password: true,
}

let mock
let wrapper

function setup(patchReply) {
  mock = mockHttp((config) => {
    if (config.url === '/books/categories/') return [200, CATEGORIES]
    if (config.url === '/users/me/' && config.method === 'patch') return patchReply(config)
    return [404, null]
  })
  const pinia = createPinia()
  setActivePinia(pinia)
  const auth = useAuthStore()
  auth.accessToken = 'token'
  auth.me = ME
  wrapper = mount(ProfileSettingsForm, { global: { plugins: [pinia] }, attachTo: document.body })
  return auth
}

const submitButton = () => wrapper.find('button[type="submit"]')

beforeEach(() => {
  document.body.innerHTML = ''
})

afterEach(() => {
  mock?.restore()
  wrapper?.unmount()
})

describe('ProfileSettingsForm', () => {
  it('바뀐 내용이 없으면 저장 버튼이 꺼져 있다', async () => {
    setup(() => [200, ME])
    await flushPromises()
    expect(submitButton().attributes('disabled')).toBeDefined()

    await wrapper.find('textarea[name="bio"]').setValue('새 소개')
    expect(submitButton().attributes('disabled')).toBeUndefined()
    expect(wrapper.emitted('update:dirty').at(-1)).toEqual([true])
  })

  it('서버 에러: email 은 필드에, favorite_category_ids 는 장르 선택 영역에 보여 준다', async () => {
    setup(() => [
      400,
      {
        code: 'validation_error',
        message: '입력값을 확인해 주세요.',
        details: {
          email: ['이미 사용 중인 이메일이에요.'],
          favorite_category_ids: ['존재하지 않는 카테고리예요.'],
        },
      },
    ])
    await flushPromises()
    await wrapper.find('input[name="email"]').setValue('taken@example.com')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    const email = wrapper.find('input[name="email"]')
    expect(email.attributes('aria-invalid')).toBe('true')
    expect(wrapper.text()).toContain('이미 사용 중인 이메일이에요.')
    expect(wrapper.find('.picker__error').text()).toBe('존재하지 않는 카테고리예요.')
    expect(wrapper.find('.form-alert').exists()).toBe(false)
  })

  it('저장에 성공하면 auth.me 를 갱신하고 다시 깨끗한 상태가 된다', async () => {
    const auth = setup((config) => {
      const body = JSON.parse(config.data)
      return [200, { ...ME, bio: body.bio, favorite_categories: CATEGORIES }]
    })
    await flushPromises()
    await wrapper.find('textarea[name="bio"]').setValue('  책 읽는 정원사  ')
    const chips = wrapper.findAll('.picker button[aria-pressed]')
    await chips[1].trigger('click')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    const patch = mock.calls.find((c) => c.method === 'patch')
    expect(JSON.parse(patch.data)).toEqual({
      email: 'g@example.com',
      bio: '책 읽는 정원사',
      favorite_category_ids: [1, 2],
    })
    expect(auth.me.bio).toBe('책 읽는 정원사')
    expect(submitButton().attributes('disabled')).toBeDefined()
    expect(wrapper.emitted('update:dirty').at(-1)).toEqual([false])
  })
})
