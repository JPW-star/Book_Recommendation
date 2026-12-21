import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import AiHistoryItem from '@/components/ai/AiHistoryItem.vue'
import AiRecommendForm from '@/components/ai/AiRecommendForm.vue'
import AiResultList from '@/components/ai/AiResultList.vue'
import { ALL_CATEGORIES, buildRecommendationPayload } from '@/components/ai/useRecommendation'
import { DIFFICULTIES, MOODS } from '@/utils/constants'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
const OPTIONS = {
  categories: [
    { id: 2, name: '소설', slug: 'novel', book_count: 10 },
    { id: 5, name: '인문', slug: 'humanities', book_count: 4 },
  ],
  moods: MOODS,
  difficulties: DIFFICULTIES,
}
const book = (id) => ({
  id,
  title: `책 ${id}`,
  author: '저자',
  cover: '',
  category: { id: 2, name: '소설' },
  rating_avg: null,
  rating_count: 0,
})

let mock
let pinia

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
    ],
  })
}

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => mock?.restore())

describe('AiRecommendForm — 전체 분야', () => {
  const mountForm = () =>
    mount(AiRecommendForm, { props: { options: OPTIONS }, global: { plugins: [pinia] } })
  const categoryRadios = (wrapper) => wrapper.findAll('input[name="ai-category"]')

  it("장르 칩 맨 앞에 '전체 분야'가 있고, 기본은 아무것도 고르지 않은 상태다", () => {
    const wrapper = mountForm()

    const labels = wrapper
      .findAll('fieldset')[0]
      .findAll('label')
      .map((l) => l.text())
    expect(labels).toEqual(['전체 분야', '소설', '인문'])
    expect(categoryRadios(wrapper).some((r) => r.element.checked)).toBe(false)
  })

  it('장르를 고르지 않고 제출하면 에러, 전체 분야를 고르면 category: null 로 나간다', async () => {
    const wrapper = mountForm()

    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('submit')).toBeUndefined()
    expect(wrapper.text()).toContain('장르를 골라 주세요.')

    await categoryRadios(wrapper)[0].setValue(true)
    await wrapper.find('input[name="ai-mood"][value="calm"]').setValue(true)
    await wrapper.find('input[name="ai-difficulty"][value="normal"]').setValue(true)
    await wrapper.find('form').trigger('submit')

    const [form] = wrapper.emitted('submit')[0]
    expect(form.category).toBe(ALL_CATEGORIES)
    expect(buildRecommendationPayload(form)).toEqual({
      category: null,
      mood: 'calm',
      difficulty: 'normal',
    })
  })
})

describe('AiHistoryItem — 저장된 피드백·전체 분야', () => {
  const ENTRY = {
    id: 41,
    params: {
      category: null,
      category_name: null,
      mood: 'calm',
      difficulty: 'normal',
      extra_request: '',
    },
    source: 'AI',
    items: [
      { book: book(1), reason: '잔잔해요', feedback: 1 },
      { book: book(2), reason: '따뜻해요', feedback: -1 },
      { book: book(3), reason: '좋아요', feedback: null },
    ],
    created_at: '2026-12-20T10:00:00+09:00',
  }

  async function mountItem(entry = ENTRY) {
    const router = makeRouter()
    await router.push('/')
    return mount(AiHistoryItem, {
      props: { entry, options: OPTIONS },
      global: { plugins: [pinia, router] },
    })
  }

  const groups = (wrapper) => wrapper.findAll('[role="group"]')
  const pressed = (group) =>
    group.findAll('button').map((b) => b.attributes('aria-pressed') === 'true')

  it("category 가 null 이면 조건에 '전체 분야'를 보여 준다", async () => {
    const wrapper = await mountItem()
    const conditions = wrapper.find('[aria-label="추천 조건"]').text()
    expect(conditions).toContain('전체 분야')
    expect(conditions).toContain('잔잔한')
    expect(conditions).toContain('일반 독서')
  })

  it('책마다 저장된 피드백(1/-1/null)대로 눌린 채로 시작하고 감사 문구는 없다', async () => {
    const wrapper = await mountItem()

    const all = groups(wrapper)
    expect(all).toHaveLength(3)
    expect(pressed(all[0])).toEqual([true, false])
    expect(pressed(all[1])).toEqual([false, true])
    expect(pressed(all[2])).toEqual([false, false])
    expect(wrapper.text()).not.toContain('의견 고마워요!')
  })

  it('👍 였던 책에 👎 를 누르면 upsert 로 -1 을 보내고 바로 바뀐다', async () => {
    mock = mockHttp(() => [204, null])
    const wrapper = await mountItem()

    await groups(wrapper)[0].findAll('button')[1].trigger('click')
    await flushPromises()

    expect(mock.calls).toHaveLength(1)
    expect(mock.calls[0].method).toBe('post')
    expect(mock.calls[0].url).toBe('/recommendations/41/feedback/')
    expect(JSON.parse(mock.calls[0].data)).toEqual({ book_id: 1, value: -1 })
    expect(pressed(groups(wrapper)[0])).toEqual([false, true])
    expect(groups(wrapper)[0].text()).toContain('의견 고마워요!')
  })

  it('이미 눌린 버튼을 다시 누르면 요청하지 않는다', async () => {
    mock = mockHttp(() => [204, null])
    const wrapper = await mountItem()

    await groups(wrapper)[1].findAll('button')[1].trigger('click')
    await flushPromises()

    expect(mock.calls).toHaveLength(0)
  })

  it('실패하면 저장돼 있던 값으로 되돌린다', async () => {
    mock = mockHttp(() => [500, { code: 'server_error', message: '오류' }])
    const wrapper = await mountItem()

    await groups(wrapper)[0].findAll('button')[1].trigger('click')
    await flushPromises()

    expect(pressed(groups(wrapper)[0])).toEqual([true, false])
    expect(groups(wrapper)[0].text()).not.toContain('의견 고마워요!')
  })

  it('카테고리가 있으면 그 이름을 보여 준다', async () => {
    const wrapper = await mountItem({
      ...ENTRY,
      params: { ...ENTRY.params, category: 5, category_name: '인문' },
    })
    const conditions = wrapper.find('[aria-label="추천 조건"]').text()
    expect(conditions).toContain('인문')
    expect(conditions).not.toContain('전체 분야')
  })
})

describe('대체 추천 안내 (fallback_reason)', () => {
  const result = (extra) => ({
    id: 7,
    source: 'FALLBACK',
    items: [{ book: book(1), reason: '인기 도서' }],
    ...extra,
  })

  async function mountResult(value) {
    const router = makeRouter()
    await router.push('/')
    return mount(AiResultList, {
      props: { result: value },
      global: { plugins: [pinia, router] },
    })
  }

  it('not_configured 면 준비 중 문구이고 다시 시도 안내가 없다', async () => {
    const wrapper = await mountResult(result({ fallback_reason: 'not_configured' }))
    const note = wrapper.find('[role="note"]').text()
    expect(note).toContain('AI 추천이 아직 준비되지 않아')
    expect(note).not.toContain('다시 시도')
  })

  it('unavailable 이면 지연 문구와 다시 시도 안내', async () => {
    const wrapper = await mountResult(result({ fallback_reason: 'unavailable' }))
    const note = wrapper.find('[role="note"]').text()
    expect(note).toContain('지연')
    expect(note).toContain('잠시 후 다시 시도하면')
  })

  it("partial 이면 '일부 대체 추천' 배지", async () => {
    const wrapper = await mountResult(result({ fallback_reason: 'partial' }))
    expect(wrapper.text()).toContain('일부 대체 추천')
    expect(wrapper.find('[role="note"]').text()).toContain('일부는 인기 도서로 채웠어요')
  })

  it('fallback_reason 이 없으면(구 백엔드) 중립 문구, AI 추천이면 안내 없음', async () => {
    const neutral = await mountResult(result({}))
    expect(neutral.find('[role="note"]').text()).not.toContain('지연')
    expect(neutral.text()).toContain('대체 추천')

    const ai = await mountResult({ ...result({}), source: 'AI' })
    expect(ai.find('[role="note"]').exists()).toBe(false)
    expect(ai.text()).toContain('AI 추천')
  })

  it('추천 기록도 같은 규칙으로 배지·문구를 보여 준다', async () => {
    const router = makeRouter()
    await router.push('/')
    const wrapper = mount(AiHistoryItem, {
      props: {
        entry: {
          id: 9,
          params: { category: 2, category_name: '소설', mood: 'calm', difficulty: 'normal' },
          source: 'FALLBACK',
          fallback_reason: 'no_candidates',
          items: [{ book: book(1), reason: '', feedback: null }],
          created_at: '2026-12-20T10:00:00+09:00',
        },
        options: OPTIONS,
      },
      global: { plugins: [pinia, router] },
    })
    expect(wrapper.text()).toContain('대체 추천')
    expect(wrapper.text()).toContain('조건에 맞는 새 후보가 부족해')
  })
})
