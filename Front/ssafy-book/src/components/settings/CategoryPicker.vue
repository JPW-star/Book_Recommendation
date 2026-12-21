<script setup>
/**
 * CategoryPicker — 관심 장르 선택(토글 칩, fieldset/legend). 카테고리는 books 스토어 캐시를 쓴다.
 *
 * v-model: 선택한 category id 배열
 * Props: max(기본 5), error(서버 에러 문구), label
 */
import { computed, ref, useId } from 'vue'

import { useAsync } from '@/composables/useAsync'
import { useBookStore } from '@/stores/books'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import Chip from '@/components/common/Chip.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import { FAVORITE_CATEGORY_MAX, toggleCategory } from './profileForm'

const selected = defineModel({ type: Array, default: () => [] })

const props = defineProps({
  max: { type: Number, default: FAVORITE_CATEGORY_MAX },
  error: { type: String, default: '' },
  label: { type: String, default: '관심 장르' },
})

const books = useBookStore()
const {
  loading,
  error: loadError,
  execute: load,
} = useAsync(() => books.fetchCategories(), { immediate: true })

const uid = useId()
const hintId = `category-hint-${uid}`
const errorId = `category-error-${uid}`
const notice = ref('')

const categories = computed(() => books.categories)
const describedBy = computed(() => [hintId, props.error && errorId].filter(Boolean).join(' '))

function toggle(id) {
  const { next, limited } = toggleCategory(selected.value, id, props.max)
  notice.value = limited ? `관심 장르는 최대 ${props.max}개까지 고를 수 있어요.` : ''
  if (!limited) selected.value = next
}
</script>

<template>
  <fieldset class="picker" :aria-describedby="describedBy">
    <legend class="picker__legend">
      {{ label }}
      <span class="picker__count">{{ selected.length }} / {{ max }}</span>
    </legend>
    <p :id="hintId" class="picker__hint">
      AI 추천과 맞춤 도서가 처음 고를 때 참고해요. 최대 {{ max }}개까지 고를 수 있어요.
    </p>

    <div v-if="loading && !categories.length" class="picker__chips" aria-busy="true">
      <span class="sr-only">장르 목록을 불러오는 중</span>
      <Skeleton v-for="n in 8" :key="n" width="76px" height="32px" radius="pill" />
    </div>
    <div v-else-if="loadError" class="picker__status" role="alert">
      <p>장르 목록을 불러오지 못했어요.</p>
      <BaseButton size="sm" variant="secondary" @click="load()">
        <template #icon><AppIcon name="refresh" :size="16" /></template>
        다시 시도
      </BaseButton>
    </div>
    <p v-else-if="!categories.length" class="picker__status">아직 고를 수 있는 장르가 없어요.</p>
    <div v-else class="picker__chips">
      <Chip
        v-for="category in categories"
        :key="category.id"
        as="button"
        :selected="selected.includes(category.id)"
        @click="toggle(category.id)"
      >
        <template v-if="selected.includes(category.id)" #icon>
          <AppIcon name="check" :size="14" />
        </template>
        {{ category.name }}
      </Chip>
    </div>

    <p class="picker__notice" aria-live="polite">{{ notice }}</p>
    <p v-if="error" :id="errorId" class="picker__error" role="alert">{{ error }}</p>
  </fieldset>
</template>

<style scoped>
.picker {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.picker__legend {
  display: flex;
  align-items: baseline;
  gap: var(--sp-2);
  padding: 0;
  margin-bottom: var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-strong);
}

.picker__count {
  font-size: var(--fs-12);
  font-weight: 500;
  color: var(--text-muted);
}

.picker__hint,
.picker__notice,
.picker__error,
.picker__status p {
  margin: 0;
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.picker__notice {
  color: var(--warning-text);
}

.picker__error {
  color: var(--danger-strong);
}

.picker__chips {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
  padding-block: var(--sp-1);
}

.picker__status {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-3) var(--sp-4);
  background: var(--warm-50);
  border: 1px dashed var(--warm-400);
  border-radius: var(--radius-md);
}
</style>
