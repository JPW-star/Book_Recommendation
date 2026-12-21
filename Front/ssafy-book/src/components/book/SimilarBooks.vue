<script setup>
/**
 * SimilarBooks — '비슷한 책' 섹션(GET /books/{id}/similar/, 최대 8권). bookId 가 바뀌면 다시 불러온다.
 *
 * Props
 * - bookId (필수)
 */
import { computed, useId, watch } from 'vue'

import { getSimilarBooks } from '@/api/books'
import { useAsync } from '@/composables/useAsync'
import BaseButton from '@/components/common/BaseButton.vue'
import BookGrid from './BookGrid.vue'

const props = defineProps({
  bookId: { type: Number, required: true },
})

const headingId = `similar-${useId()}`
const { data, error, loading, execute, reset } = useAsync((id) => getSimilarBooks(id), {
  initialData: [],
})

const books = computed(() => {
  const list = Array.isArray(data.value) ? data.value : (data.value?.results ?? [])
  return list.filter((book) => book.id !== props.bookId)
})

watch(
  () => props.bookId,
  (id) => {
    reset()
    execute(id)
  },
  { immediate: true },
)
</script>

<template>
  <section class="similar" :aria-labelledby="headingId" :aria-busy="loading ? 'true' : undefined">
    <h2 :id="headingId" class="similar__title">비슷한 책</h2>

    <div v-if="error" class="similar__error" role="alert">
      <p>비슷한 책을 불러오지 못했어요.</p>
      <BaseButton size="sm" variant="secondary" @click="execute(bookId)">다시 시도</BaseButton>
    </div>
    <p v-else-if="!loading && !books.length" class="similar__empty">
      아직 비슷한 책을 찾지 못했어요.
    </p>
    <BookGrid
      v-else
      :books="books"
      :loading="loading"
      :skeleton-count="4"
      variant="compact"
      label="비슷한 책 목록"
    />
  </section>
</template>

<style scoped>
.similar {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.similar__title {
  font-size: var(--fs-20);
  color: var(--text-strong);
}

.similar__error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3);
  color: var(--danger-strong);
  font-size: var(--fs-14);
}

.similar__empty {
  color: var(--text-muted);
  font-size: var(--fs-14);
}
</style>
