<script setup>
/**
 * AppLogo — 책 + 잎사귀 마크와 워드마크. 헤더·푸터·인증 화면에서 쓴다.
 * Props: compact(마크만), subtitle(부제 표시)
 */
defineProps({
  compact: { type: Boolean, default: false },
  subtitle: { type: Boolean, default: true },
})
</script>

<template>
  <span class="logo" :class="{ 'logo--compact': compact }">
    <svg class="logo__mark" viewBox="0 0 40 40" fill="none" aria-hidden="true" focusable="false">
      <rect x="8" y="10" width="24" height="20" rx="2" fill="currentColor" opacity="0.1" />
      <path d="M10 12a1 1 0 0 1 1-1h8v18h-8a1 1 0 0 1-1-1V12Z" fill="currentColor" opacity="0.2" />
      <path d="M21 11h8a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1h-8V11Z" fill="currentColor" opacity="0.3" />
      <path d="M20 11v18" stroke="currentColor" stroke-width="1" opacity="0.4" />
      <g class="logo__leaf">
        <path d="M20 6s4 3 4 8-4 8-4 8-4-3-4-8 4-8 4-8Z" fill="currentColor" />
        <path d="M20 10v8" stroke="var(--warm-50)" stroke-width="1.5" stroke-linecap="round" />
      </g>
    </svg>
    <span v-if="!compact" class="logo__text">
      <span class="logo__title">Book the Garden</span>
      <span v-if="subtitle" class="logo__subtitle">Your Reading Sanctuary</span>
    </span>
  </span>
</template>

<style scoped>
.logo {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-3);
  color: var(--garden-600);
}

.logo__mark {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.logo__leaf {
  transform-origin: 20px 20px;
  transition: transform var(--dur) var(--ease);
}

a:hover .logo__leaf {
  transform: scale(1.08) translateY(-1px);
}

.logo__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.logo__title {
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.02em;
  color: var(--garden-800);
  white-space: nowrap;
}

.logo__subtitle {
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.03em;
  color: var(--garden-600);
  white-space: nowrap;
}
</style>
