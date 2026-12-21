<script setup>
/**
 * ForYouSection — '취향 저격 추천' (GET /recommendations/for-you/, 로그인 사용자 전용, 최대 12권).
 * 부모가 로그인했을 때만 그린다. 실패하면 섹션 전체를 조용히 숨긴다(홈의 다른 섹션에 영향 없음).
 * 새 사용자에게는 인기 도서가 올 수도 있으므로 섹션 문구는 개인화를 단정하지 않고, 책마다 서버가 준 이유(reason)를 보여 준다.
 */
import { computed } from 'vue'

import { getForYou } from '@/api/recommendations'
import { useAsync } from '@/composables/useAsync'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import BookCarousel from '@/components/book/BookCarousel.vue'
import HomeSection from './HomeSection.vue'

const { data, error, loading } = useAsync(getForYou, { immediate: true, initialData: [] })

/** RecItem[] {book, reason} */
const items = computed(() =>
  (Array.isArray(data.value) ? data.value : (data.value?.results ?? [])).filter(
    (item) => item?.book?.id,
  ),
)
const books = computed(() => items.value.map((item) => item.book))
</script>

<template>
  <HomeSection
    v-if="!error"
    eyebrow="For You"
    title="취향 저격 추천"
    description="책마다 고른 이유를 함께 적어 두었어요."
    :more-to="{ name: 'ai' }"
    more-label="AI에게 더 물어보기"
  >
    <EmptyState
      v-if="!loading && !items.length"
      icon="🌱"
      title="아직 취향을 알아 가는 중이에요"
      description="읽은 책을 서재에 담고 별점을 남기면 맞춤 추천이 시작돼요."
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" :to="{ name: 'books' }">
          책 담으러 가기
        </BaseButton>
      </template>
    </EmptyState>
    <div v-else :aria-busy="loading ? 'true' : undefined">
      <BookCarousel :books="books" :loading="loading" label="취향 저격 추천 도서">
        <template #meta="{ index }">
          <p v-if="items[index]?.reason" class="for-you__reason">{{ items[index].reason }}</p>
        </template>
      </BookCarousel>
    </div>
  </HomeSection>
</template>

<style scoped>
.for-you__reason {
  font-size: var(--fs-12);
  line-height: 1.5;
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
}
</style>
