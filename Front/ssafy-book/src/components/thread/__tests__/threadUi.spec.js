import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import ThreadActions from '@/components/thread/ThreadActions.vue'
import ThreadArticle from '@/components/thread/ThreadArticle.vue'
import ThreadCard from '@/components/thread/ThreadCard.vue'
import ThreadLikeButton from '@/components/thread/ThreadLikeButton.vue'

const Stub = { render: () => null }
const THREAD = {
  id: 9,
  title: '좋은 책',
  excerpt: '밑줄 긋고 싶은 문장이 많았다.',
  content: '본문',
  book: {
    id: 3,
    title: '아주 긴 제목을 가진 책이라 두 줄로 넘어가는 책',
    author: '저자',
    cover: '',
  },
  user: { id: 1, username: 'garden', rank: 'R2' },
  like_count: 2,
  comment_count: 1,
  is_liked: false,
  created_at: '2026-12-20T10:00:00+09:00',
  updated_at: '2026-12-20T10:00:00+09:00',
}

let pinia
let router

beforeEach(async () => {
  pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/threads/:id', name: 'threadDetail', component: Stub },
      { path: '/threads/:id/edit', name: 'threadEdit', component: Stub },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
      { path: '/users/:username', name: 'profile', component: Stub },
    ],
  })
  await router.push('/')
})

const mountWith = (component, props) =>
  mount(component, { props, global: { plugins: [pinia, router] } })

describe("staff 전용 '숨김' 배지", () => {
  it('ThreadCard: is_hidden 이 true 일 때만 배지를 보여 준다', () => {
    const hidden = mountWith(ThreadCard, { thread: { ...THREAD, is_hidden: true } })
    expect(hidden.find('.thread-card__hidden').exists()).toBe(true)
    expect(hidden.find('.thread-card__hidden').text()).toBe('숨김 처리된 글')
    expect(hidden.find('.thread-card__hidden').attributes('title')).toBe('숨김 처리된 글')

    // staff 가 아니면 키가 없다 / staff 라도 숨김이 아니면 false
    expect(mountWith(ThreadCard, { thread: THREAD }).text()).not.toContain('숨김')
    expect(mountWith(ThreadCard, { thread: { ...THREAD, is_hidden: false } }).text()).not.toContain(
      '숨김',
    )
  })

  it('ThreadCard(compact)에서도 보인다', () => {
    const wrapper = mountWith(ThreadCard, {
      thread: { ...THREAD, is_hidden: true },
      variant: 'compact',
    })
    expect(wrapper.text()).toContain('숨김')
  })

  it('ThreadArticle: 제목 위에 배지를 보여 준다', () => {
    const hidden = mountWith(ThreadArticle, { thread: { ...THREAD, is_hidden: true } })
    expect(hidden.find('.thread-article__hidden').text()).toContain('숨김')
    expect(
      mountWith(ThreadArticle, { thread: THREAD }).find('.thread-article__hidden').exists(),
    ).toBe(false)
  })
})

describe('ThreadActions — 숨김 해제', () => {
  const STAFF = { canEdit: false, canDelete: true, canReport: true }

  it('canUnhide 면 숨김 해제 버튼이 unhide 를 내보낸다', async () => {
    const wrapper = mountWith(ThreadActions, { threadId: 9, permissions: STAFF, canUnhide: true })
    const button = wrapper.findAll('button').find((b) => b.text().includes('숨김 해제'))

    await button.trigger('click')

    expect(wrapper.emitted('unhide')).toHaveLength(1)
  })

  it('기본(canUnhide=false)에는 버튼이 없다', () => {
    const wrapper = mountWith(ThreadActions, { threadId: 9, permissions: STAFF })
    expect(wrapper.text()).not.toContain('숨김 해제')
  })
})

describe('ThreadCard 표지', () => {
  it('책 표지가 줄어들지 않도록 전용 클래스가 붙는다', () => {
    const wrapper = mountWith(ThreadCard, { thread: THREAD })
    expect(wrapper.find('.thread-card__book .thread-card__cover').exists()).toBe(true)
  })
})

describe('ThreadLikeButton 접근 가능한 이름', () => {
  it("'좋아요 N개'로 읽히고 눌림 상태는 aria-pressed 로 알린다", async () => {
    const wrapper = mountWith(ThreadLikeButton, { liked: false, count: 2 })
    const button = wrapper.find('button')

    expect(button.attributes('aria-label')).toBe('좋아요 2개')
    expect(button.attributes('aria-pressed')).toBe('false')
    // 화면 글자는 보조기기에서 숨겨 이름이 '좋아요 , 2 개'처럼 쪼개지지 않는다
    button.findAll('span').forEach((span) => expect(span.attributes('aria-hidden')).toBe('true'))

    await wrapper.setProps({ liked: true, count: 1234 })
    expect(button.attributes('aria-label')).toBe('좋아요 1,234개')
    expect(button.attributes('aria-pressed')).toBe('true')
  })

  it('요청 중(busy)에는 toggle 을 내보내지 않는다', async () => {
    const wrapper = mountWith(ThreadLikeButton, { liked: false, count: 0, busy: true })
    await wrapper.find('button').trigger('click')
    expect(wrapper.emitted('toggle')).toBeUndefined()
    expect(wrapper.find('button').attributes('aria-disabled')).toBe('true')
  })
})
