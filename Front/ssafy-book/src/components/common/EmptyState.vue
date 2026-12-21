<script setup>
/**
 * EmptyState — 빈 목록·준비 중·에러 안내.
 *
 * Props
 * - icon: 이모지 문자열(장식) — #icon 슬롯으로 교체 가능
 * - title (필수), description
 * - compact: 여백 축소(카드 안 등)
 * - tone: 'default' | 'error' (error 면 role=alert)
 *
 * Slots: icon, default(설명 교체/추가), action(버튼 등)
 *
 * @example
 * <EmptyState icon="📚" title="아직 기록이 없어요" description="첫 스레드를 남겨 보세요.">
 *   <template #action><BaseButton :to="{ name: 'books' }">책 고르기</BaseButton></template>
 * </EmptyState>
 */
defineProps({
  icon: { type: String, default: '🌱' },
  title: { type: String, required: true },
  description: { type: String, default: '' },
  compact: { type: Boolean, default: false },
  tone: { type: String, default: 'default', validator: (v) => ['default', 'error'].includes(v) },
  headingLevel: { type: Number, default: 2 },
})
</script>

<template>
  <div
    class="empty"
    :class="{ 'empty--compact': compact, 'empty--error': tone === 'error' }"
    :role="tone === 'error' ? 'alert' : undefined"
  >
    <div class="empty__icon" aria-hidden="true">
      <slot name="icon">{{ icon }}</slot>
    </div>
    <component :is="`h${headingLevel}`" class="empty__title">{{ title }}</component>
    <p v-if="description" class="empty__description">{{ description }}</p>
    <slot />
    <div v-if="$slots.action" class="empty__action">
      <slot name="action" />
    </div>
  </div>
</template>

<style scoped>
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  padding: var(--sp-16) var(--sp-6);
  text-align: center;
  color: var(--text-muted);
}

.empty--compact {
  padding: var(--sp-8) var(--sp-4);
}

.empty__icon {
  display: grid;
  place-items: center;
  width: 72px;
  height: 72px;
  margin-bottom: var(--sp-2);
  font-size: var(--fs-32);
  background: var(--garden-50);
  border-radius: 50%;
}

.empty--compact .empty__icon {
  width: 56px;
  height: 56px;
  font-size: var(--fs-24);
}

.empty--error .empty__icon {
  background: var(--danger-soft);
}

.empty__title {
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.empty__description {
  max-width: 420px;
  font-size: var(--fs-14);
}

.empty__action {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--sp-2);
  margin-top: var(--sp-4);
}
</style>
