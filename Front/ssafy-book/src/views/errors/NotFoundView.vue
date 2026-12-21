<script setup>
/** NotFoundView — 404 (없는 경로, staff 전용 화면에 접근한 일반 사용자). */
import { useRoute } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import PageShell from '@/components/layout/PageShell.vue'

const route = useRoute()
</script>

<template>
  <PageShell width="narrow">
    <section class="not-found" aria-labelledby="not-found-title">
      <p class="not-found__code" aria-hidden="true">
        4<span class="not-found__leaf"><AppIcon name="leaf" :size="64" :stroke-width="1.5" /></span
        >4
      </p>
      <h1 id="not-found-title" class="not-found__title">페이지를 찾을 수 없어요</h1>
      <p class="not-found__description">
        요청하신 <code class="not-found__path">{{ route.path }}</code> 페이지가 없거나 옮겨졌어요.
        <br />
        주소를 다시 확인하거나 아래에서 다른 곳으로 이동해 보세요.
      </p>
      <div class="not-found__actions">
        <BaseButton :to="{ name: 'home' }">
          <template #icon><AppIcon name="home" :size="18" /></template>
          홈으로
        </BaseButton>
        <BaseButton variant="secondary" :to="{ name: 'books' }">
          <template #icon><AppIcon name="book" :size="18" /></template>
          도서 둘러보기
        </BaseButton>
      </div>
    </section>
  </PageShell>
</template>

<style scoped>
.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-4);
  padding: var(--sp-12) 0;
  text-align: center;
}

.not-found__code {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  font-family: var(--font-serif);
  font-size: clamp(4rem, 14vw, 7rem);
  font-weight: 700;
  line-height: 1;
  color: var(--garden-700);
}

.not-found__leaf {
  display: grid;
  place-items: center;
  width: 1em;
  height: 1em;
  color: var(--garden-500);
  background: var(--garden-50);
  border-radius: 50%;
}

.not-found__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
}

.not-found__description {
  max-width: 480px;
  color: var(--text-muted);
}

.not-found__path {
  padding: 2px 6px;
  font-size: var(--fs-14);
  color: var(--garden-800);
  background: var(--warm-100);
  border-radius: var(--radius-sm);
  word-break: break-all;
}

.not-found__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--sp-3);
  margin-top: var(--sp-4);
}

@media (max-width: 768px) {
  .not-found__title {
    font-size: var(--fs-24);
  }
}
</style>
