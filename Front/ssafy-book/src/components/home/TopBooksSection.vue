<script setup>
/** TopBooksSection — '이번 주 인기 도서' (GET /books/top/, 10권) 캐러셀. */
import { computed } from 'vue'

import { getTopBooks } from '@/api/books'
import { useAsync } from '@/composables/useAsync'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import BookCarousel from '@/components/book/BookCarousel.vue'
import HomeSection from './HomeSection.vue'

const { data, error, loading, execute } = useAsync(getTopBooks, {
  immediate: true,
  initialData: [],
})

const books = computed(() => (Array.isArray(data.value) ? data.value : (data.value?.results ?? [])))
</script>

<template>
  <HomeSection
    eyebrow="Weekly Best"
    title="이번 주 인기 도서"
    description="독자들이 가장 많이 담고, 기록하고, 별점을 남긴 책이에요."
    :more-to="{ name: 'books' }"
    more-label="전체 보기"
  >
    <EmptyState
      v-if="error"
      tone="error"
      icon="⚠️"
      title="인기 도서를 불러오지 못했어요"
      :description="error.message"
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" @click="execute()">다시 시도</BaseButton>
      </template>
    </EmptyState>
    <EmptyState
      v-else-if="!loading && !books.length"
      icon="📚"
      title="아직 집계된 인기 도서가 없어요"
      :heading-level="3"
      compact
    />
    <div v-else :aria-busy="loading ? 'true' : undefined">
      <BookCarousel :books="books" :loading="loading" label="이번 주 인기 도서" show-rank />
    </div>
  </HomeSection>
</template>
