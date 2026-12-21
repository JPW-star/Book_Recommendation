<script setup>
/**
 * 스레드 작성/수정
 * - 작성 /books/:id/threads/new — GET /books/{id}/ 로 책 요약을 보여 주고 POST /threads/
 * - 수정 /threads/:id/edit      — GET /threads/{id}/ 로 채우고 PATCH. 작성자가 아니면 상세로 돌려보낸다(책은 바꿀 수 없음).
 * 작성 중 이탈 확인(useUnsavedChangesGuard), 서버 필드 에러 표시, 성공하면 스레드 상세로 이동한다.
 */
import { computed, nextTick, ref, shallowRef, watch } from 'vue'
import { useRouter } from 'vue-router'

import { getBook } from '@/api/books'
import { getFieldErrors, normalizeError } from '@/api/http'
import { createThread, getThread, updateThread } from '@/api/threads'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import PageShell from '@/components/layout/PageShell.vue'
import ThreadBookSummary from '@/components/thread/ThreadBookSummary.vue'
import ThreadForm from '@/components/thread/ThreadForm.vue'
import { isOwnedBy } from '@/components/thread/permissions'
import {
  buildThreadPayload,
  createEmptyForm,
  formFromThread,
  isSameForm,
  validateThreadForm,
} from '@/components/thread/threadForm'
import { useToast } from '@/composables/useToast'
import { useUnsavedChangesGuard } from '@/composables/useUnsavedChangesGuard'
import { useAuthStore } from '@/stores/auth'

const props = defineProps({
  /** 새 글: /books/:id/threads/new */
  bookId: { type: Number, default: null },
  /** 수정: /threads/:id/edit */
  threadId: { type: Number, default: null },
  mode: { type: String, default: 'create', validator: (v) => ['create', 'edit'].includes(v) },
})

const auth = useAuthStore()
const router = useRouter()
const toast = useToast()

const isEdit = computed(() => props.mode === 'edit')
const FIELDS = ['title', 'content', 'read_date']

/** @type {import('vue').Ref<'loading'|'ready'|'notFound'|'error'>} */
const status = ref('loading')
const loadError = shallowRef(null)
const book = shallowRef(null)
const form = ref(createEmptyForm())
const initial = ref(createEmptyForm())
const errors = ref({})
const submitting = ref(false)
const root = ref(null)

let loadSeq = 0
async function load() {
  const seq = ++loadSeq
  status.value = 'loading'
  errors.value = {}
  try {
    if (isEdit.value) {
      const thread = await getThread(props.threadId)
      if (seq !== loadSeq) return
      const viewer = { isLoggedIn: auth.isLoggedIn, meId: auth.me?.id ?? null }
      if (!isOwnedBy(thread, viewer)) {
        toast.error('본인이 작성한 스레드만 수정할 수 있어요.')
        router.replace({ name: 'threadDetail', params: { id: props.threadId } })
        return
      }
      book.value = thread.book
      initial.value = formFromThread(thread)
    } else {
      const data = await getBook(props.bookId)
      if (seq !== loadSeq) return
      book.value = data
      initial.value = createEmptyForm()
    }
    form.value = { ...initial.value }
    status.value = 'ready'
  } catch (e) {
    if (seq !== loadSeq) return
    loadError.value = normalizeError(e)
    status.value = loadError.value.status === 404 ? 'notFound' : 'error'
  }
}

watch(() => [props.mode, props.bookId, props.threadId], load, { immediate: true })

const isDirty = computed(() => status.value === 'ready' && !isSameForm(form.value, initial.value))
const { allowLeave } = useUnsavedChangesGuard(isDirty)

async function focusFirstError() {
  await nextTick()
  root.value?.querySelector('[aria-invalid="true"]')?.focus()
}

async function submit() {
  if (submitting.value || status.value !== 'ready') return
  errors.value = validateThreadForm(form.value)
  if (Object.keys(errors.value).length) {
    focusFirstError()
    return
  }

  submitting.value = true
  try {
    const payload = buildThreadPayload(form.value, { mode: props.mode, bookId: props.bookId })
    const saved = isEdit.value
      ? await updateThread(props.threadId, payload)
      : await createThread(payload)
    allowLeave()
    toast.success(isEdit.value ? '스레드를 수정했어요.' : '독서 기록을 남겼어요 🌱')
    router.replace({ name: 'threadDetail', params: { id: saved?.id ?? props.threadId } })
  } catch (e) {
    const fields = getFieldErrors(e)
    errors.value = fields
    if (FIELDS.some((key) => fields[key])) focusFirstError()
    else toast.error(fields.book || fields.non_field_errors || e)
  } finally {
    submitting.value = false
  }
}

function cancel() {
  if (window.history.state?.back) router.back()
  else if (isEdit.value) router.push({ name: 'threadDetail', params: { id: props.threadId } })
  else router.push({ name: 'bookDetail', params: { id: props.bookId } })
}

const backTo = computed(() =>
  isEdit.value ? { name: 'threadDetail', params: { id: props.threadId } } : { name: 'books' },
)
</script>

<template>
  <PageShell width="narrow">
    <PageHeader
      :eyebrow="isEdit ? '독서 기록 수정' : '새 독서 기록'"
      :title="isEdit ? '스레드 수정' : '스레드 쓰기'"
      :description="
        isEdit
          ? '책은 바꿀 수 없어요. 제목과 내용, 읽은 날을 고칠 수 있어요.'
          : '이 책을 읽고 떠오른 생각을 남겨 보세요.'
      "
    />

    <div v-if="status === 'loading'" class="form-view__loading" aria-busy="true">
      <span class="sr-only" role="status">불러오는 중</span>
      <Skeleton height="88px" radius="lg" />
      <Skeleton variant="text" height="2.75em" />
      <Skeleton height="280px" radius="md" />
    </div>

    <EmptyState
      v-else-if="status === 'notFound'"
      icon="🍂"
      :title="isEdit ? '스레드를 찾을 수 없어요' : '책을 찾을 수 없어요'"
      description="삭제되었거나 주소가 잘못되었을 수 있어요."
    >
      <template #action>
        <BaseButton :to="isEdit ? { name: 'threads' } : { name: 'books' }">
          {{ isEdit ? '커뮤니티로' : '도서 둘러보기' }}
        </BaseButton>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="status === 'error'"
      tone="error"
      icon="🥀"
      title="정보를 불러오지 못했어요"
      :description="loadError?.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="load">다시 시도</BaseButton>
        <BaseButton variant="ghost" :to="backTo">돌아가기</BaseButton>
      </template>
    </EmptyState>

    <div v-else ref="root" class="form-view">
      <ThreadBookSummary
        v-if="book"
        :book="book"
        :label="isEdit ? '기록한 책' : '이 책에 대해 기록해요'"
      />
      <ThreadForm
        v-model="form"
        :mode="mode"
        :errors="errors"
        :submitting="submitting"
        @submit="submit"
        @cancel="cancel"
      />
    </div>
  </PageShell>
</template>

<style scoped>
.form-view,
.form-view__loading {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  margin-top: var(--sp-8);
  padding: var(--sp-8);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xs);
}

@media (max-width: 768px) {
  .form-view,
  .form-view__loading {
    margin-top: var(--sp-6);
    padding: var(--sp-5);
    border-radius: var(--radius-lg);
  }
}
</style>
