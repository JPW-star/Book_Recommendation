<script setup>
/**
 * HeroBookStack — 히어로 오른쪽의 추천 도서 3권(GET /books/featured/). 살짝 기울어진 표지 더미.
 * 각 표지는 상세로 가는 링크다(접근 가능한 이름 = 책 제목). 움직임은 hover/focus 때의 짧은 전환뿐이다.
 * 불러오지 못하면 장식용 빈 표지와 '다시 시도' 버튼을 보여 준다.
 */
import { computed, useId } from 'vue'
import { RouterLink } from 'vue-router'

import { getFeaturedBooks } from '@/api/books'
import { useAsync } from '@/composables/useAsync'
import BookCover from '@/components/common/BookCover.vue'
import Skeleton from '@/components/common/Skeleton.vue'

const headingId = `hero-books-${useId()}`

const { data, error, loading, execute } = useAsync(getFeaturedBooks, {
  immediate: true,
  initialData: [],
})

const books = computed(() =>
  (Array.isArray(data.value) ? data.value : (data.value?.results ?? [])).slice(0, 3),
)
</script>

<template>
  <div class="hero-books" :aria-busy="loading ? 'true' : undefined">
    <h2 :id="headingId" class="sr-only">이번 주 추천 도서</h2>

    <ul v-if="books.length" class="hero-books__list" :aria-labelledby="headingId">
      <li
        v-for="(book, index) in books"
        :key="book.id"
        class="hero-books__item"
        :class="`hero-books__item--${index + 1}`"
      >
        <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }" class="hero-books__link">
          <BookCover :src="book.cover" :title="book.title" :author="book.author" eager />
          <span class="hero-books__caption" aria-hidden="true">{{ book.title }}</span>
        </RouterLink>
      </li>
    </ul>

    <div v-else class="hero-books__list" aria-hidden="true">
      <div
        v-for="n in 3"
        :key="n"
        class="hero-books__item hero-books__placeholder"
        :class="`hero-books__item--${n}`"
      >
        <Skeleton v-if="loading" aspect="2 / 3" radius="md" />
        <span v-else class="hero-books__blank" />
      </div>
    </div>

    <p v-if="error && !loading" class="hero-books__error">
      추천 도서를 불러오지 못했어요.
      <button type="button" class="hero-books__retry" @click="execute()">다시 시도</button>
    </p>
  </div>
</template>

<style scoped>
.hero-books {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-4);
}

.hero-books__list {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  margin: 0;
  padding: var(--sp-8) 0 var(--sp-6);
  list-style: none;
}

.hero-books__item {
  position: relative;
  width: clamp(110px, 14vw, 176px);
  margin-inline: calc(var(--sp-4) * -1);
  transition: transform var(--dur) var(--ease);
}

.hero-books__item--1 {
  z-index: 1;
  transform: translateY(var(--sp-6)) rotate(-7deg);
}

.hero-books__item--2 {
  z-index: 2;
  transform: scale(1.08);
}

.hero-books__item--3 {
  z-index: 1;
  transform: translateY(var(--sp-6)) rotate(7deg);
}

.hero-books__item:hover,
.hero-books__item:focus-within {
  z-index: 3;
  transform: translateY(calc(var(--sp-2) * -1)) rotate(0) scale(1.1);
}

.hero-books__link {
  display: block;
  border-radius: var(--radius-md);
  text-decoration: none;
}

.hero-books__link :deep(.cover) {
  box-shadow: var(--shadow-lg);
  border: 3px solid var(--surface);
}

.hero-books__caption {
  position: absolute;
  left: 50%;
  bottom: calc(var(--sp-3) * -1);
  max-width: 120%;
  padding: var(--sp-1) var(--sp-3);
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--text-strong);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  background: var(--header-bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow-sm);
  opacity: 0;
  transform: translate(-50%, var(--sp-1));
  transition:
    opacity var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
  pointer-events: none;
}

.hero-books__item:hover .hero-books__caption,
.hero-books__item:focus-within .hero-books__caption {
  opacity: 1;
  transform: translate(-50%, 0);
}

.hero-books__placeholder :deep(.skeleton) {
  box-shadow: var(--shadow-md);
}

.hero-books__blank {
  display: block;
  aspect-ratio: 2 / 3;
  background: linear-gradient(160deg, var(--garden-100), var(--warm-300));
  border: 3px solid var(--surface);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
}

.hero-books__error {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.hero-books__retry {
  margin-left: var(--sp-1);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: underline;
  text-underline-offset: 3px;
}
</style>
