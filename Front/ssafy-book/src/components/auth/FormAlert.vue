<script setup>
/**
 * FormAlert — 폼 전체에 대한 안내/에러 상자. message 가 비면 아무것도 그리지 않는다.
 * 필드 에러 없이 폼 에러만 있을 때 useFormErrors().focusFirstInvalid 가 이 상자로 포커스를 옮긴다
 * (tabindex=-1, data-form-alert).
 *
 * Props
 * - message: 보여 줄 문장
 * - tone: 'error'(role=alert, 기본) | 'info'(role=status)
 */
import AppIcon from '@/components/common/AppIcon.vue'

defineProps({
  message: { type: String, default: '' },
  tone: { type: String, default: 'error', validator: (v) => ['error', 'info'].includes(v) },
})
</script>

<template>
  <div
    v-if="message"
    class="form-alert"
    :class="`form-alert--${tone}`"
    :role="tone === 'error' ? 'alert' : 'status'"
    tabindex="-1"
    data-form-alert
  >
    <AppIcon :name="tone === 'error' ? 'alert' : 'info'" :size="18" class="form-alert__icon" />
    <p class="form-alert__text">{{ message }}</p>
  </div>
</template>

<style scoped>
.form-alert {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-2);
  padding: var(--sp-3) var(--sp-4);
  font-size: var(--fs-14);
  line-height: 1.5;
  border-radius: var(--radius-md);
  border: 1px solid;
}

.form-alert:focus {
  outline: none;
}

.form-alert:focus-visible {
  box-shadow: var(--focus-ring);
}

.form-alert--error {
  color: var(--danger-strong);
  background: var(--danger-soft);
  border-color: var(--danger);
}

.form-alert--info {
  color: var(--text);
  background: var(--garden-50);
  border-color: var(--garden-200);
}

.form-alert__icon {
  flex-shrink: 0;
  margin-top: 1px;
}

.form-alert__text {
  margin: 0;
}
</style>
