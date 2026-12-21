<script setup>
/**
 * ShelfControl — 내 서재 상태(읽고 싶은 / 읽는 중 / 다 읽음) + 내 별점 + 읽은 날짜 + 서재에서 빼기.
 * PUT/DELETE /books/{id}/shelf/ 를 낙관적으로 반영하고 실패하면 되돌린다(useShelfEntry).
 * 로그인하지 않았으면 조작할 때 로그인 화면으로 안내한다(requireAuth).
 *
 * Props
 * - bookId (필수)
 * - initialEntry: BookDetail.my_shelf (ShelfOut | null). 바뀌면 부모가 :key 로 다시 만든다.
 *
 * Emits: change(entry: ShelfOut|null) — 화면에 보이는 값이 바뀔 때마다(롤백 포함). 부모는 집계값 보정에 쓴다.
 */
import { nextTick, ref, useId, watch } from 'vue'

import { useConfirm } from '@/composables/useConfirm'
import { useRequireAuth } from '@/composables/useRequireAuth'
import { useToast } from '@/composables/useToast'
import { SHELF_STATUS } from '@/utils/constants'
import { formatRelative } from '@/utils/format'
import AppIcon from '@/components/common/AppIcon.vue'
import Spinner from '@/components/common/Spinner.vue'
import StarRating from '@/components/common/StarRating.vue'
import ShelfDates from './ShelfDates.vue'
import ShelfStatusButtons from './ShelfStatusButtons.vue'
import { useShelfEntry } from './useShelfEntry'

const props = defineProps({
  bookId: { type: Number, required: true },
  initialEntry: { type: Object, default: null },
})

const emit = defineEmits(['change'])

const LOGIN_MESSAGE = '서재에 담으려면 로그인이 필요해요.'

const toast = useToast()
const confirm = useConfirm()
const { isLoggedIn, requireAuth } = useRequireAuth()

const { entry, saving, setStatus, setRating, setDates, remove } = useShelfEntry(
  () => props.bookId,
  props.initialEntry,
  { onError: (error) => toast.error(error) },
)

watch(entry, (value) => emit('change', value))

const headingId = `shelf-${useId()}`
const statusButtons = ref(null)
const announcement = ref('')

function onStatus(status) {
  if (!requireAuth(LOGIN_MESSAGE)) return
  if (entry.value?.status === status) return
  setStatus(status)
  announcement.value = `서재에 ‘${SHELF_STATUS[status].label}’ 책으로 담았어요.`
}

function onRating(value) {
  if (!requireAuth(LOGIN_MESSAGE)) return
  const wasEmpty = !entry.value
  setRating(value)
  if (!value) announcement.value = '내 별점을 지웠어요.'
  else if (wasEmpty) announcement.value = `별점 ${value}점을 남기고 ‘다 읽음’으로 담았어요.`
  else announcement.value = `내 별점 ${value}점`
}

async function onRemove() {
  if (!entry.value) return
  if (entry.value.rating || entry.value.started_at) {
    const ok = await confirm({
      title: '서재에서 빼기',
      message: '내 별점과 읽은 날짜도 함께 지워져요.',
      confirmText: '빼기',
      tone: 'danger',
    })
    if (!ok) return
  }
  remove()
  announcement.value = '서재에서 뺐어요.'
  await nextTick()
  statusButtons.value?.focus()
}
</script>

<template>
  <section class="shelf" :aria-labelledby="headingId" :aria-busy="saving ? 'true' : undefined">
    <div class="shelf__head">
      <h2 :id="headingId" class="shelf__title">내 서재</h2>
      <span v-if="saving" class="shelf__saving">
        <Spinner size="sm" decorative />
        저장 중
      </span>
    </div>

    <ShelfStatusButtons ref="statusButtons" :status="entry?.status ?? null" @select="onStatus" />

    <div class="shelf__rating">
      <span class="shelf__label" aria-hidden="true">내 별점</span>
      <StarRating
        :model-value="entry?.rating ?? null"
        interactive
        size="lg"
        label="내 별점"
        @update:model-value="onRating"
      />
    </div>
    <p v-if="!entry" class="shelf__hint">
      {{
        isLoggedIn
          ? '별점을 남기면 ‘다 읽음’으로 담겨요.'
          : '로그인하면 서재에 담고 별점을 남길 수 있어요.'
      }}
    </p>

    <ShelfDates
      v-if="entry && entry.status !== SHELF_STATUS.WISH.value"
      :status="entry.status"
      :started-at="entry.started_at"
      :finished-at="entry.finished_at"
      @update="setDates"
    />

    <div v-if="entry" class="shelf__footer">
      <span v-if="entry.updated_at" class="shelf__updated">
        {{ formatRelative(entry.updated_at) }} 저장됨
      </span>
      <button type="button" class="shelf__remove" @click="onRemove">
        <AppIcon name="trash" :size="16" />
        서재에서 빼기
      </button>
    </div>

    <p class="sr-only" role="status">{{ announcement }}</p>
  </section>
</template>

<style scoped>
.shelf {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

.shelf__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-2);
}

.shelf__title {
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.shelf__saving {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.shelf__rating {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
}

.shelf__label {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-muted);
}

.shelf__hint {
  margin-top: calc(var(--sp-2) * -1);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.shelf__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-2);
  padding-top: var(--sp-3);
  border-top: 1px solid var(--border);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.shelf__remove {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  margin-left: auto;
  padding: var(--sp-1) var(--sp-2);
  font-size: var(--fs-14);
  color: var(--danger-strong);
  border-radius: var(--radius-sm);
}

.shelf__remove:hover {
  background: var(--danger-soft);
}
</style>
