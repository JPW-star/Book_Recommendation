import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import StarRating from '@/components/common/StarRating.vue'

describe('StarRating (표시 모드)', () => {
  it('값을 aria-label 과 채움 너비로 보여 준다', () => {
    const wrapper = mount(StarRating, { props: { modelValue: 3.5, count: 12, showValue: true } })

    const graphic = wrapper.get('[role="img"]')
    expect(graphic.attributes('aria-label')).toBe('별점 5점 만점에 3.5점')
    expect(wrapper.get('.stars__row--fill').attributes('style')).toContain('width: 70%')
    expect(wrapper.text()).toContain('3.5')
    expect(wrapper.text()).toContain('12')
    expect(wrapper.find('[role="radio"]').exists()).toBe(false)
  })

  it('문자열 값(Decimal)도 받는다', () => {
    const wrapper = mount(StarRating, { props: { modelValue: '4.0' } })
    expect(wrapper.get('[role="img"]').attributes('aria-label')).toBe('별점 5점 만점에 4.0점')
  })

  it('값이 없으면 "없음"으로 읽힌다', () => {
    const wrapper = mount(StarRating, { props: { modelValue: null } })
    expect(wrapper.get('[role="img"]').attributes('aria-label')).toBe('별점 없음')
  })
})

describe('StarRating (입력 모드)', () => {
  it('radiogroup 과 1~5점 radio 를 그린다', () => {
    const wrapper = mount(StarRating, {
      props: { modelValue: 3, interactive: true, label: '내 별점' },
    })

    expect(wrapper.get('[role="radiogroup"]').attributes('aria-label')).toBe('내 별점')
    const radios = wrapper.findAll('[role="radio"]')
    expect(radios).toHaveLength(5)
    expect(radios.map((r) => r.attributes('aria-checked'))).toEqual([
      'false',
      'false',
      'true',
      'false',
      'false',
    ])
    // 선택된 별만 Tab 으로 들어갈 수 있다(roving tabindex)
    expect(radios[2].attributes('tabindex')).toBe('0')
    expect(radios[0].attributes('tabindex')).toBe('-1')
    expect(radios[3].attributes('aria-label')).toBe('4점')
  })

  it('클릭하면 해당 점수를 내보내고, 같은 점수를 다시 누르면 해제한다', async () => {
    const wrapper = mount(StarRating, { props: { modelValue: 3, interactive: true } })
    const radios = wrapper.findAll('[role="radio"]')

    await radios[3].trigger('click')
    expect(wrapper.emitted('update:modelValue')[0]).toEqual([4])
    expect(wrapper.emitted('change')[0]).toEqual([4])

    // v-model 처럼 부모가 값을 반영한 뒤 같은 별을 다시 누르면 null
    await wrapper.setProps({ modelValue: 4 })
    await radios[3].trigger('click')
    expect(wrapper.emitted('update:modelValue')[1]).toEqual([null])
  })

  it('방향키·Home·End 로 점수를 바꾼다', async () => {
    const wrapper = mount(StarRating, { props: { modelValue: 3, interactive: true } })
    const radio = wrapper.findAll('[role="radio"]')[2]

    await radio.trigger('keydown', { key: 'ArrowRight' })
    await radio.trigger('keydown', { key: 'Home' })
    await radio.trigger('keydown', { key: 'End' })

    expect(wrapper.emitted('update:modelValue')).toEqual([[4], [1], [5]])
  })

  it('disabled 면 바꿀 수 없다', async () => {
    const wrapper = mount(StarRating, {
      props: { modelValue: 2, interactive: true, disabled: true },
    })
    await wrapper.findAll('[role="radio"]')[4].trigger('click')
    expect(wrapper.emitted('update:modelValue')).toBeUndefined()
  })
})
