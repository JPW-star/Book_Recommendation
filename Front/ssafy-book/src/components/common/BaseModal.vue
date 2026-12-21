<script setup>
/**
 * BaseModal — 접근성 대화상자(Teleport to body).
 * role=dialog, aria-modal, Esc 로 닫기, Tab 포커스 트랩, 닫힐 때 이전 포커스 복원, 배경 스크롤 잠금.
 *
 * v-model: boolean (열림 여부)
 * Props
 * - title: 제목(aria-labelledby). 없으면 ariaLabel 을 넘긴다.
 * - description: 제목 아래 설명(aria-describedby)
 * - size: 'sm'(400) | 'md'(560) | 'lg'(800)
 * - variant: 'dialog'(가운데) | 'drawer'(오른쪽에서 열리는 패널, 모바일 내비 등)
 * - role: 'dialog' | 'alertdialog'
 * - closeOnBackdrop / closeOnEsc: 기본 true
 * - hideClose: 닫기(X) 버튼 숨김
 * - initialFocus: 열릴 때 포커스할 요소의 CSS 선택자(없으면 첫 포커스 가능 요소 → 패널)
 * - ariaLabel: title 이 없을 때의 접근 가능한 이름
 *
 * Slots: default(본문), header(제목 영역 교체), footer({ close })
 * Emits: update:modelValue, close(닫힐 때 한 번), opened(열리고 포커스 이동 후)
 *
 * @example
 * <BaseModal v-model="open" title="팔로워">
 *   ...
 *   <template #footer="{ close }"><BaseButton @click="close">닫기</BaseButton></template>
 * </BaseModal>
 */
import { nextTick, onBeforeUnmount, ref, useId, watch } from 'vue'

import { getFocusableElements, layerStack, lockScroll, unlockScroll } from '@/utils/dom'
import AppIcon from './AppIcon.vue'
import BaseButton from './BaseButton.vue'

const open = defineModel({ type: Boolean, default: false })

const props = defineProps({
  title: { type: String, default: '' },
  description: { type: String, default: '' },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg'].includes(v) },
  variant: { type: String, default: 'dialog', validator: (v) => ['dialog', 'drawer'].includes(v) },
  role: { type: String, default: 'dialog' },
  closeOnBackdrop: { type: Boolean, default: true },
  closeOnEsc: { type: Boolean, default: true },
  hideClose: { type: Boolean, default: false },
  initialFocus: { type: String, default: '' },
  ariaLabel: { type: String, default: '' },
})

const emit = defineEmits(['close', 'opened'])

const uid = useId()
const titleId = `${uid}-title`
const descId = `${uid}-desc`
const layerId = Symbol('modal')

const panel = ref(null)
let previouslyFocused = null
let active = false
let backdropPointerDown = false

function close() {
  if (!open.value) return
  open.value = false
}

function focusInitial() {
  const el = panel.value
  if (!el) return
  const preferred = props.initialFocus ? el.querySelector(props.initialFocus) : null
  const target = preferred ?? getFocusableElements(el).find((node) => !node.dataset.modalClose)
  ;(target ?? el).focus({ preventScroll: true })
}

function onKeydown(event) {
  if (!active || !layerStack.isTop(layerId)) return
  if (event.key === 'Escape' && props.closeOnEsc) {
    event.stopPropagation()
    close()
    return
  }
  if (event.key !== 'Tab' || !panel.value) return
  const focusable = getFocusableElements(panel.value)
  if (focusable.length === 0) {
    event.preventDefault()
    panel.value.focus()
    return
  }
  const first = focusable[0]
  const last = focusable[focusable.length - 1]
  const current = document.activeElement
  if (!panel.value.contains(current)) {
    event.preventDefault()
    first.focus()
  } else if (event.shiftKey && (current === first || current === panel.value)) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && current === last) {
    event.preventDefault()
    first.focus()
  }
}

async function activate() {
  if (active) return
  active = true
  previouslyFocused = document.activeElement
  layerStack.push(layerId)
  lockScroll()
  document.addEventListener('keydown', onKeydown, true)
  await nextTick()
  focusInitial()
  emit('opened')
}

function deactivate({ restoreFocus = true } = {}) {
  if (!active) return
  active = false
  layerStack.remove(layerId)
  unlockScroll()
  document.removeEventListener('keydown', onKeydown, true)
  emit('close')
  const target = previouslyFocused
  previouslyFocused = null
  if (restoreFocus && target && typeof target.focus === 'function' && target.isConnected) {
    target.focus({ preventScroll: true })
  }
}

watch(open, (value) => (value ? activate() : deactivate()), { immediate: true })

onBeforeUnmount(() => deactivate())

function onBackdropPointerDown(event) {
  backdropPointerDown = event.target === event.currentTarget
}

function onBackdropClick(event) {
  const fromBackdrop = backdropPointerDown && event.target === event.currentTarget
  backdropPointerDown = false
  if (fromBackdrop && props.closeOnBackdrop) close()
}
</script>

<template>
  <Teleport to="body">
    <Transition :name="variant === 'drawer' ? 'modal-drawer' : 'modal-fade'" appear>
      <div
        v-if="open"
        class="modal"
        :class="`modal--${variant}`"
        @pointerdown="onBackdropPointerDown"
        @click="onBackdropClick"
      >
        <div
          ref="panel"
          class="modal__panel"
          :class="`modal__panel--${size}`"
          :role="role"
          aria-modal="true"
          :aria-labelledby="title ? titleId : undefined"
          :aria-label="!title && ariaLabel ? ariaLabel : undefined"
          :aria-describedby="description ? descId : undefined"
          tabindex="-1"
        >
          <header v-if="title || $slots.header || !hideClose" class="modal__header">
            <slot name="header">
              <h2 v-if="title" :id="titleId" class="modal__title">{{ title }}</h2>
            </slot>
            <BaseButton
              v-if="!hideClose"
              class="modal__close"
              variant="ghost"
              size="sm"
              icon-only
              aria-label="닫기"
              data-modal-close="true"
              @click="close"
            >
              <AppIcon name="close" />
            </BaseButton>
          </header>
          <p v-if="description" :id="descId" class="modal__description">{{ description }}</p>
          <div class="modal__body">
            <slot />
          </div>
          <footer v-if="$slots.footer" class="modal__footer">
            <slot name="footer" :close="close" />
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--sp-4);
  background: var(--overlay);
  overscroll-behavior: contain;
}

.modal__panel {
  position: relative;
  display: flex;
  flex-direction: column;
  width: 100%;
  max-height: calc(100dvh - var(--sp-8));
  background: var(--surface);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

.modal__panel:focus-visible {
  box-shadow: var(--shadow-lg), var(--focus-ring);
}

.modal__panel--sm {
  max-width: 400px;
}

.modal__panel--md {
  max-width: 560px;
}

.modal__panel--lg {
  max-width: 800px;
}

.modal__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-4);
  padding: var(--sp-5) var(--sp-6) 0;
}

.modal__title {
  font-size: var(--fs-20);
  color: var(--text-strong);
}

.modal__close {
  margin-left: auto;
  margin-right: calc(var(--sp-2) * -1);
}

.modal__description {
  padding: var(--sp-2) var(--sp-6) 0;
  color: var(--text-muted);
  font-size: var(--fs-14);
}

.modal__body {
  flex: 1;
  min-height: 0;
  padding: var(--sp-5) var(--sp-6);
  overflow-y: auto;
}

.modal__footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--sp-2);
  padding: var(--sp-4) var(--sp-6) var(--sp-5);
  border-top: 1px solid var(--warm-200);
}

/* ---------- Drawer ---------- */
.modal--drawer {
  justify-content: flex-end;
  align-items: stretch;
  padding: 0;
}

.modal--drawer .modal__panel {
  max-width: min(360px, 88vw);
  max-height: none;
  height: 100%;
  border-radius: var(--radius-xl) 0 0 var(--radius-xl);
}

/* ---------- Transitions ---------- */
.modal-fade-enter-active,
.modal-fade-leave-active,
.modal-drawer-enter-active,
.modal-drawer-leave-active {
  transition: opacity var(--dur) var(--ease);
}

.modal-fade-enter-active .modal__panel,
.modal-fade-leave-active .modal__panel,
.modal-drawer-enter-active .modal__panel,
.modal-drawer-leave-active .modal__panel {
  transition: transform var(--dur) var(--ease);
}

.modal-fade-enter-from,
.modal-fade-leave-to,
.modal-drawer-enter-from,
.modal-drawer-leave-to {
  opacity: 0;
}

.modal-fade-enter-from .modal__panel,
.modal-fade-leave-to .modal__panel {
  transform: translateY(12px) scale(0.98);
}

.modal-drawer-enter-from .modal__panel,
.modal-drawer-leave-to .modal__panel {
  transform: translateX(100%);
}

@media (max-width: 480px) {
  .modal--dialog {
    align-items: flex-end;
    padding: 0;
  }

  .modal--dialog .modal__panel {
    max-width: none;
    border-radius: var(--radius-xl) var(--radius-xl) 0 0;
  }
}
</style>
