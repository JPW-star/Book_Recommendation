<script setup>
/** ProfileHeaderSkeleton — 프로필 헤더를 불러오는 동안의 자리표시자. */
import Skeleton from '@/components/common/Skeleton.vue'
</script>

<template>
  <div class="header-skeleton" aria-busy="true">
    <span class="sr-only" role="status">프로필을 불러오는 중</span>
    <div class="header-skeleton__main">
      <Skeleton variant="circle" height="96px" />
      <div class="header-skeleton__info">
        <Skeleton variant="text" width="40%" height="2rem" />
        <Skeleton variant="text" :lines="2" />
      </div>
    </div>
    <Skeleton height="10px" width="min(560px, 100%)" radius="pill" />
    <div class="header-skeleton__stats">
      <Skeleton v-for="n in 4" :key="n" height="64px" />
    </div>
  </div>
</template>

<style scoped>
.header-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  padding: var(--sp-8);
  background: var(--surface-muted);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-xl);
}

.header-skeleton__main {
  display: flex;
  align-items: center;
  gap: var(--sp-6);
}

.header-skeleton__info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
}

.header-skeleton__stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--sp-3);
}

@media (max-width: 480px) {
  .header-skeleton {
    padding: var(--sp-6) var(--sp-4);
  }

  .header-skeleton__stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
