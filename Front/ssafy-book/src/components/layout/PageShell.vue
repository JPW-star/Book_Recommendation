<script setup>
/**
 * PageShell — 페이지 본문 컨테이너(가로 폭 + 위아래 여백). 헤더 높이만큼의 오프셋은 App.vue 의 <main> 이 처리한다.
 *
 * Props
 * - width: 'default'(1200) | 'narrow'(720, 폼·글 읽기) | 'wide'(1440) | 'full'(여백만)
 * - as: 루트 태그(기본 div)
 * - flush: 위아래 여백 없음(히어로가 맨 위에 붙는 페이지)
 */
defineProps({
  width: {
    type: String,
    default: 'default',
    validator: (v) => ['default', 'narrow', 'wide', 'full'].includes(v),
  },
  as: { type: String, default: 'div' },
  flush: { type: Boolean, default: false },
})
</script>

<template>
  <component
    :is="as"
    class="page-shell"
    :class="[`page-shell--${width}`, { 'page-shell--flush': flush }]"
  >
    <slot />
  </component>
</template>

<style scoped>
.page-shell {
  width: 100%;
  max-width: var(--container);
  margin-inline: auto;
  padding: var(--sp-10) var(--sp-6) var(--sp-16);
}

.page-shell--narrow {
  max-width: calc(720px + var(--sp-6) * 2);
}

.page-shell--wide {
  max-width: calc(1440px + var(--sp-6) * 2);
}

.page-shell--full {
  max-width: none;
}

.page-shell--flush {
  padding-block: 0;
}

@media (max-width: 768px) {
  .page-shell {
    padding: var(--sp-6) var(--sp-4) var(--sp-12);
  }

  .page-shell--flush {
    padding-block: 0;
  }
}
</style>
