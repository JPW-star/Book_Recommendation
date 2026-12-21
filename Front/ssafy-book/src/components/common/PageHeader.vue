<script setup>
/**
 * PageHeader — 페이지 제목 영역(h1).
 *
 * Props: title(필수), description, eyebrow(제목 위 작은 라벨), align('left'|'center')
 * Slots: actions(오른쪽 버튼들), default(제목 아래 추가 내용 — 탭·필터 등)
 */
defineProps({
  title: { type: String, required: true },
  description: { type: String, default: '' },
  eyebrow: { type: String, default: '' },
  align: { type: String, default: 'left', validator: (v) => ['left', 'center'].includes(v) },
})
</script>

<template>
  <header class="page-header" :class="`page-header--${align}`">
    <div class="page-header__row">
      <div class="page-header__text">
        <p v-if="eyebrow" class="page-header__eyebrow">{{ eyebrow }}</p>
        <h1 class="page-header__title">{{ title }}</h1>
        <p v-if="description" class="page-header__description">{{ description }}</p>
      </div>
      <div v-if="$slots.actions" class="page-header__actions">
        <slot name="actions" />
      </div>
    </div>
    <slot />
  </header>
</template>

<style scoped>
.page-header {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
  margin-bottom: var(--sp-8);
}

.page-header__row {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--sp-4);
}

.page-header--center .page-header__row {
  justify-content: center;
  text-align: center;
}

.page-header__text {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
}

.page-header__eyebrow {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-600);
  letter-spacing: 0.02em;
}

.page-header__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  color: var(--text-strong);
}

.page-header__description {
  max-width: 640px;
  color: var(--text-muted);
}

.page-header--center .page-header__description {
  margin-inline: auto;
}

.page-header__actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
}

@media (max-width: 768px) {
  .page-header {
    margin-bottom: var(--sp-6);
  }

  .page-header__title {
    font-size: var(--fs-24);
  }
}
</style>
