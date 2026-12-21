import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import CommentItem from '@/components/comment/CommentItem.vue'

const Stub = { render: () => null }
const COMMENT = {
  id: 5,
  thread: 9,
  user: { id: 2, username: 'reader', rank: 'R1' },
  content: '저도 그 장면이 좋았어요.',
  is_owner: false,
  created_at: '2026-12-20T10:00:00+09:00',
  updated_at: '2026-12-20T10:00:00+09:00',
}
const STAFF = { canEdit: false, canDelete: true, canReport: true }

let pinia
let router

beforeEach(async () => {
  pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/users/:username', name: 'profile', component: Stub },
    ],
  })
  await router.push('/')
})

const mountItem = (props) =>
  mount(CommentItem, {
    props: { permissions: STAFF, ...props },
    global: { plugins: [pinia, router] },
  })
const unhideButton = (wrapper) =>
  wrapper.findAll('button').find((b) => b.text().includes('숨김 해제'))

describe('CommentItem — 숨김 댓글 (staff)', () => {
  it('is_hidden 이 true 면 숨김 배지와 숨김 해제 버튼을 보여 주고 unhide(comment) 를 내보낸다', async () => {
    const comment = { ...COMMENT, is_hidden: true }
    const wrapper = mountItem({ comment })

    expect(wrapper.find('header').text()).toContain('숨김 처리된 댓글')
    await unhideButton(wrapper).trigger('click')

    expect(wrapper.emitted('unhide')).toEqual([[comment]])
  })

  it('unhiding 이면 버튼이 로딩 상태다', () => {
    const wrapper = mountItem({ comment: { ...COMMENT, is_hidden: true }, unhiding: true })
    const button = unhideButton(wrapper)
    expect(button.attributes('aria-busy')).toBe('true')
  })

  it('숨김이 아니거나 키가 없으면(일반 사용자) 배지도 버튼도 없다', () => {
    expect(mountItem({ comment: COMMENT }).text()).not.toContain('숨김')
    expect(mountItem({ comment: { ...COMMENT, is_hidden: false } }).text()).not.toContain('숨김')
  })

  it('권한 버튼이 하나도 없어도 숨김 댓글이면 해제 버튼은 보인다', () => {
    const wrapper = mountItem({
      comment: { ...COMMENT, is_hidden: true },
      permissions: { canEdit: false, canDelete: false, canReport: false },
    })
    expect(unhideButton(wrapper)).toBeTruthy()
  })
})
