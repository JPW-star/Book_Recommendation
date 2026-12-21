<script setup>
/**
 * AiForYouStrip — "취향 저격 추천" 가로 목록 (GET /recommendations/for-you/, LLM 미사용·즉시 응답).
 * 기록이 없는 사용자는 인기 도서로 채워지므로 섹션 문구는 개인화를 단정하지 않고, 책마다 서버가 준 reason 을 보여 준다.
 * 로딩·빈 목록·에러 상태를 모두 그린다.
 */
import { computed } from 'vue'

import { getForYou } from '@/api/recommendations'
import BookCard from '@/components/book/BookCard.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import { useAsync } from '@/composables/useAsync'

const { data, loading, error, execute } = useAsync(() => getForYou(), { immediate: true })

const items = computed(() => {
  const raw = Array.isArray(data.value) ? data.value : (data.value?.results ?? [])
  return raw.filter((item) => item?.book)
})
</script>

<template>
  <section class="for-you" aria-labelledby="for-you-title">
    <header class="for-you__header">
      <div>
        <h2 id="for-you-title" class="for-you__title">취향 저격 추천</h2>
        <p class="for-you__description">책마다 고른 이유를 함께 적어 두었어요.</p>
      </div>
      <BaseButton v-if="error" variant="secondary" size="sm" :loading="loading" @click="execute()">
        다시 시도
      </BaseButton>
    </header>

    <div v-if="loading && !data" class="for-you__list" aria-busy="true">
      <span class="sr-only" role="status">추천 도서를 불러오는 중</span>
      <div v-for="n in 6" :key="n" class="for-you__item" aria-hidden="true">
        <Skeleton aspect="2 / 3" radius="md" />
        <Skeleton variant="text" :lines="2" />
      </div>
    </div>

    <p v-else-if="error" class="for-you__error" role="alert">
      추천 도서를 불러오지 못했어요. {{ error.message }}
    </p>

    <div v-else-if="items.length === 0" class="for-you__empty">
      <p>서재에 책을 담거나 별점을 남기면 취향에 꼭 맞는 책을 골라 드릴게요.</p>
      <BaseButton variant="secondary" size="sm" :to="{ name: 'books' }">도서 둘러보기</BaseButton>
    </div>

    <ul v-else class="for-you__list" role="list">
      <li v-for="item in items" :key="item.book.id" class="for-you__item">
        <BookCard :book="item.book" :show-category="false" />
        <p v-if="item.reason" class="for-you__reason">{{ item.reason }}</p>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.for-you {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.for-you__header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--sp-3);
}

.for-you__title {
  font-family: var(--font-serif);
  font-size: var(--fs-24);
}

.for-you__description {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.for-you__list {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: 148px;
  gap: var(--sp-5);
  margin: 0;
  padding: var(--sp-2) var(--sp-1) var(--sp-4);
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scroll-snap-type: x proximity;
  list-style: none;
}

.for-you__item {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
  scroll-snap-align: start;
}

.for-you__reason {
  font-size: var(--fs-12);
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
}

.for-you__error {
  padding: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--danger-strong);
  background: var(--danger-soft);
  border-radius: var(--radius-md);
}

.for-you__empty {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
  padding: var(--sp-5);
  color: var(--text);
  background: var(--warm-100);
  border-radius: var(--radius-lg);
}

@media (max-width: 480px) {
  .for-you__list {
    grid-auto-columns: 128px;
    gap: var(--sp-4);
  }
}
</style>
