<script setup>
/** ThreadDetailSkeleton — 스레드 상세 로딩 자리표시자(장식용). 안내 문구는 sr-only 로 함께 둔다. */
import Skeleton from '@/components/common/Skeleton.vue'
</script>

<template>
  <div class="detail-skeleton" aria-busy="true">
    <span class="sr-only" role="status">스레드를 불러오는 중</span>
    <div class="detail-skeleton__book" aria-hidden="true">
      <Skeleton width="56px" aspect="2 / 3" radius="sm" />
      <div class="detail-skeleton__book-text">
        <Skeleton variant="text" width="30%" />
        <Skeleton variant="text" width="60%" />
      </div>
    </div>
    <div class="detail-skeleton__body" aria-hidden="true">
      <Skeleton variant="text" height="2em" width="75%" />
      <div class="detail-skeleton__byline">
        <Skeleton variant="circle" height="40px" />
        <Skeleton variant="text" width="120px" />
      </div>
      <Skeleton variant="text" :lines="6" />
    </div>
  </div>
</template>

<style scoped>
.detail-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  padding: var(--sp-8);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
}

.detail-skeleton__book {
  display: flex;
  align-items: center;
  gap: var(--sp-4);
  padding: var(--sp-3) var(--sp-4);
  background: var(--warm-100);
  border-radius: var(--radius-lg);
}

.detail-skeleton__book-text,
.detail-skeleton__body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
}

.detail-skeleton__byline {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
}

@media (max-width: 768px) {
  .detail-skeleton {
    padding: var(--sp-5);
  }
}
</style>
