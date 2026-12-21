<script setup>
/**
 * SettingsSection — 설정 화면의 카드 섹션(앵커 대상). 제목은 h2.
 *
 * Props: id(필수, 앵커), title(필수), description, tone('default'|'danger')
 * Slots: default
 */
defineProps({
  id: { type: String, required: true },
  title: { type: String, required: true },
  description: { type: String, default: '' },
  tone: { type: String, default: 'default', validator: (v) => ['default', 'danger'].includes(v) },
})
</script>

<template>
  <section
    :id="id"
    class="settings-section"
    :class="`settings-section--${tone}`"
    :aria-labelledby="`${id}-title`"
    tabindex="-1"
  >
    <header class="settings-section__header">
      <h2 :id="`${id}-title`" class="settings-section__title">{{ title }}</h2>
      <p v-if="description" class="settings-section__description">{{ description }}</p>
    </header>
    <slot />
  </section>
</template>

<style scoped>
.settings-section {
  padding: var(--sp-8);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  scroll-margin-top: calc(var(--header-h) + var(--sp-6));
}

.settings-section:focus-visible {
  box-shadow: var(--focus-ring);
}

.settings-section--danger {
  border-color: var(--danger);
}

.settings-section__header {
  margin-bottom: var(--sp-6);
}

.settings-section__title {
  margin: 0;
  font-size: var(--fs-20);
  font-weight: 700;
  color: var(--text-strong);
}

.settings-section--danger .settings-section__title {
  color: var(--danger-strong);
}

.settings-section__description {
  margin: var(--sp-2) 0 0;
  font-size: var(--fs-14);
  color: var(--text-muted);
}

@media (max-width: 480px) {
  .settings-section {
    padding: var(--sp-6) var(--sp-4);
  }
}
</style>
