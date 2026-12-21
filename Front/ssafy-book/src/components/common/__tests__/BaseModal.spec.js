import { mount } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { nextTick } from 'vue'

import BaseModal from '@/components/common/BaseModal.vue'

const mounted = []

function mountModal(props = {}, slots = {}) {
  const wrapper = mount(BaseModal, {
    props: { modelValue: true, title: '팔로워', ...props },
    slots: {
      default: '<button type="button" class="first">첫 버튼</button><input class="field" />',
      ...slots,
    },
    attachTo: document.body,
  })
  mounted.push(wrapper)
  return wrapper
}

const dialog = () => document.body.querySelector('[role="dialog"], [role="alertdialog"]')
const press = (key, options = {}) =>
  document.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, ...options }))

afterEach(() => {
  mounted.splice(0).forEach((w) => w.unmount())
  document.body.innerHTML = ''
  document.documentElement.className = ''
})

describe('BaseModal', () => {
  it('닫혀 있으면 아무것도 그리지 않는다', () => {
    mountModal({ modelValue: false })
    expect(dialog()).toBeNull()
  })

  it('열리면 body 로 텔레포트된 접근성 대화상자를 그린다', async () => {
    mountModal({ description: '나를 팔로우하는 사람들' })
    await nextTick()

    const el = dialog()
    expect(el).not.toBeNull()
    expect(el.getAttribute('aria-modal')).toBe('true')
    const title = document.getElementById(el.getAttribute('aria-labelledby'))
    expect(title.textContent).toBe('팔로워')
    const desc = document.getElementById(el.getAttribute('aria-describedby'))
    expect(desc.textContent).toBe('나를 팔로우하는 사람들')
    expect(document.documentElement.classList.contains('is-scroll-locked')).toBe(true)
  })

  it('열리면 첫 번째 포커스 가능한 요소(닫기 버튼 제외)로 포커스를 옮긴다', async () => {
    mountModal()
    await nextTick()
    await nextTick()
    expect(document.activeElement?.classList.contains('first')).toBe(true)
  })

  it('Esc 를 누르면 update:modelValue(false) 를 내보낸다', async () => {
    const wrapper = mountModal()
    await nextTick()

    press('Escape')

    expect(wrapper.emitted('update:modelValue')?.[0]).toEqual([false])
  })

  it('closeOnEsc=false 면 Esc 로 닫히지 않는다', async () => {
    const wrapper = mountModal({ closeOnEsc: false })
    await nextTick()
    press('Escape')
    expect(wrapper.emitted('update:modelValue')).toBeUndefined()
  })

  it('닫기 버튼으로 닫힌다', async () => {
    const wrapper = mountModal()
    await nextTick()

    document.body.querySelector('[aria-label="닫기"]').click()

    expect(wrapper.emitted('update:modelValue')?.[0]).toEqual([false])
  })

  it('배경을 누르면 닫히고, 패널 안을 누르면 닫히지 않는다', async () => {
    const wrapper = mountModal()
    await nextTick()

    const panel = dialog()
    panel.dispatchEvent(new Event('pointerdown', { bubbles: true }))
    panel.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    expect(wrapper.emitted('update:modelValue')).toBeUndefined()

    const backdrop = document.body.querySelector('.modal')
    backdrop.dispatchEvent(new Event('pointerdown', { bubbles: true }))
    backdrop.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    expect(wrapper.emitted('update:modelValue')?.[0]).toEqual([false])
  })

  it('closeOnBackdrop=false 면 배경 클릭으로 닫히지 않는다', async () => {
    const wrapper = mountModal({ closeOnBackdrop: false })
    await nextTick()

    const backdrop = document.body.querySelector('.modal')
    backdrop.dispatchEvent(new Event('pointerdown', { bubbles: true }))
    backdrop.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    expect(wrapper.emitted('update:modelValue')).toBeUndefined()
  })

  it('Tab 은 대화상자 안에서 순환한다', async () => {
    mountModal({ hideClose: true })
    await nextTick()
    await nextTick()
    const input = document.body.querySelector('.field')
    input.focus()

    press('Tab')

    expect(document.activeElement?.classList.contains('first')).toBe(true)
  })

  it('닫히면 열기 전 포커스로 돌아가고 스크롤 잠금을 푼다', async () => {
    const opener = document.createElement('button')
    document.body.appendChild(opener)
    opener.focus()

    const wrapper = mountModal({ modelValue: false })
    await wrapper.setProps({ modelValue: true })
    await nextTick()
    expect(document.activeElement).not.toBe(opener)

    await wrapper.setProps({ modelValue: false })
    expect(document.activeElement).toBe(opener)
    expect(document.documentElement.classList.contains('is-scroll-locked')).toBe(false)
    expect(wrapper.emitted('close')).toHaveLength(1)
  })
})
