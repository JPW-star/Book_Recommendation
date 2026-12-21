<script setup>
/** BookDetailSkeleton — 도서 상세 첫 로딩 자리표시자(aria-hidden). 로딩 알림은 부모가 한다. */
import Skeleton from '@/components/common/Skeleton.vue'
</script>

<template>
  <div class="detail-skeleton" aria-hidden="true">
    <div class="detail-skeleton__cover">
      <Skeleton aspect="2 / 3" radius="lg" />
    </div>
    <div class="detail-skeleton__info">
      <Skeleton width="72px" height="24px" radius="pill" />
      <Skeleton variant="text" width="80%" height="2em" />
      <Skeleton variant="text" width="50%" />
      <Skeleton variant="text" :lines="4" />
    </div>
    <div class="detail-skeleton__aside">
      <Skeleton height="220px" radius="lg" />
    </div>
  </div>
</template>

<style scoped>
.detail-skeleton {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr) 320px;
  gap: var(--sp-8);
  align-items: start;
}

.detail-skeleton__info {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

@media (max-width: 1024px) {
  .detail-skeleton {
    grid-template-columns: 200px minmax(0, 1fr);
  }

  .detail-skeleton__aside {
    grid-column: 1 / -1;
  }
}

@media (max-width: 768px) {
  .detail-skeleton {
    grid-template-columns: minmax(0, 1fr);
  }

  .detail-skeleton__cover {
    width: 160px;
    justify-self: center;
  }
}
</style>
