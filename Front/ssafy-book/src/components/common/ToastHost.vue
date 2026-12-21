<script setup>
/**
 * ToastHost — ui 스토어의 토스트 큐를 그린다. App.vue 에 한 번만 둔다.
 * 직접 쓰지 말고 useToast() 를 호출한다. 상태 메시지는 aria-live=polite, 에러는 assertive 로 읽힌다.
 */
import { computed } from 'vue'

import { useUiStore } from '@/stores/ui'
import AppIcon from './AppIcon.vue'

const ui = useUiStore()

const ICON = { success: 'check-circle', error: 'alert', warning: 'alert', info: 'info' }

const politeToasts = computed(() => ui.toasts.filter((t) => t.type !== 'error'))
const assertiveToasts = computed(() => ui.toasts.filter((t) => t.type === 'error'))
</script>

<template>
  <div class="toast-host">
    <div
      v-for="group in [
        { key: 'polite', items: politeToasts, live: 'polite' },
        { key: 'assertive', items: assertiveToasts, live: 'assertive' },
      ]"
      :key="group.key"
      class="toast-host__region"
      role="region"
      :aria-label="group.key === 'polite' ? '알림 메시지' : '오류 메시지'"
      :aria-live="group.live"
      aria-relevant="additions"
    >
      <TransitionGroup name="toast" tag="ul" class="toast-host__list list-reset">
        <li
          v-for="toast in group.items"
          :key="toast.id"
          class="toast"
          :class="`toast--${toast.type}`"
        >
          <AppIcon :name="ICON[toast.type] ?? 'info'" class="toast__icon" :size="20" />
          <div class="toast__content">
            <p v-if="toast.title" class="toast__title">{{ toast.title }}</p>
            <p class="toast__message">{{ toast.message }}</p>
          </div>
          <button
            type="button"
            class="toast__close"
            aria-label="알림 닫기"
            @click="ui.dismissToast(toast.id)"
          >
            <AppIcon name="close" :size="16" />
          </button>
        </li>
      </TransitionGroup>
    </div>
  </div>
</template>

<style scoped>
.toast-host {
  position: fixed;
  right: var(--sp-6);
  bottom: var(--sp-6);
  z-index: var(--z-toast);
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  width: min(380px, calc(100vw - var(--sp-8)));
  pointer-events: none;
}

.toast-host__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  margin: 0;
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-3);
  padding: var(--sp-3) var(--sp-3) var(--sp-3) var(--sp-4);
  background: var(--surface);
  border: 1px solid var(--border);
  border-left: 4px solid var(--toast-accent);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
  pointer-events: auto;
}

.toast--success {
  --toast-accent: var(--success);
}

.toast--error {
  --toast-accent: var(--danger);
}

.toast--warning {
  --toast-accent: var(--gold);
}

.toast--info {
  --toast-accent: var(--info);
}

.toast__icon {
  margin-top: 2px;
  color: var(--toast-accent);
}

.toast--warning .toast__icon {
  color: var(--warning-text);
}

.toast__content {
  flex: 1;
  min-width: 0;
}

.toast__title {
  font-weight: 700;
  color: var(--text-strong);
  font-size: var(--fs-14);
}

.toast__message {
  color: var(--text);
  font-size: var(--fs-14);
  line-height: 1.5;
}

.toast__close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
}

.toast__close:hover {
  background: var(--warm-100);
  color: var(--text-strong);
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity var(--dur) var(--ease),
    transform var(--dur) var(--ease);
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

@media (max-width: 480px) {
  .toast-host {
    right: 50%;
    bottom: var(--sp-4);
    transform: translateX(50%);
  }
}
</style>
