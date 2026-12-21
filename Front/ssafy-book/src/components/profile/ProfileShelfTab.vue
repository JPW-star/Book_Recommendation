<script setup>
/**
 * 서재 탭 — GET /users/{username}/shelf/?status= . 상태 필터 칩(전체/읽고 싶은/읽는 중/다 읽음) + 책 카드 그리드.
 * 카드 아래에 서재 상태와 서재 주인이 남긴 별점을 보여 준다.
 * Props: username(필수), isMe
 */
import { computed, reactive, ref } from 'vue'

import { getUserShelf } from '@/api/users'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { SHELF_STATUS, SHELF_STATUS_OPTIONS } from '@/utils/constants'
import BaseButton from '@/components/common/BaseButton.vue'
import Chip from '@/components/common/Chip.vue'
import StarRating from '@/components/common/StarRating.vue'
import BookCard from '@/components/book/BookCard.vue'
import AsyncListState from './AsyncListState.vue'

const props = defineProps({
  username: { type: String, required: true },
  isMe: { type: Boolean, default: false },
})

const status = ref('')
const filters = [
  { value: '', label: '전체' },
  ...SHELF_STATUS_OPTIONS.map((s) => ({ value: s.value, label: `${s.icon} ${s.label}` })),
]

const list = reactive(
  usePaginatedList((params, config) => getUserShelf(props.username, params, config), {
    params: () => ({ status: status.value || undefined }),
  }),
)

const emptyTitle = computed(() =>
  status.value ? `'${SHELF_STATUS[status.value].label}' 책이 없어요` : '서재가 아직 비어 있어요',
)
const ratingLabel = computed(() => (props.isMe ? '내 별점' : `${props.username}님의 별점`))
</script>

<template>
  <div class="shelf-tab">
    <div class="shelf-tab__filters" role="group" aria-label="서재 상태로 거르기">
      <Chip
        v-for="filter in filters"
        :key="filter.value"
        as="button"
        tone="garden"
        :selected="status === filter.value"
        @click="status = filter.value"
      >
        {{ filter.label }}
      </Chip>
    </div>

    <AsyncListState
      :list="list"
      layout="grid"
      :skeleton-count="8"
      loading-label="서재를 불러오는 중"
      error-title="서재를 불러오지 못했어요"
      empty-icon="📚"
      :empty-title="emptyTitle"
      :empty-description="isMe && !status ? '책 상세 화면에서 서재에 책을 담아 보세요.' : ''"
      end-text="서재의 모든 책을 불러왔어요"
    >
      <template #default="{ items }">
        <ul class="shelf-tab__grid list-reset">
          <li v-for="entry in items" :key="entry.id">
            <BookCard :book="entry.book" :show-rating="false">
              <template #meta>
                <div class="shelf-tab__meta">
                  <Chip v-if="SHELF_STATUS[entry.status]" size="sm" tone="garden">
                    {{ SHELF_STATUS[entry.status].icon }} {{ SHELF_STATUS[entry.status].label }}
                  </Chip>
                  <StarRating
                    v-if="entry.rating"
                    :model-value="entry.rating"
                    size="sm"
                    :label="ratingLabel"
                  />
                </div>
              </template>
            </BookCard>
          </li>
        </ul>
      </template>
      <template v-if="isMe && !status" #empty-action>
        <BaseButton :to="{ name: 'books' }">책 둘러보기</BaseButton>
      </template>
    </AsyncListState>
  </div>
</template>

<style scoped>
.shelf-tab {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.shelf-tab__filters {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
}

.shelf-tab__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: var(--sp-8) var(--sp-6);
  margin: 0;
}

.shelf-tab__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-2);
}

@media (max-width: 480px) {
  .shelf-tab__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: var(--sp-6) var(--sp-4);
  }
}
</style>
