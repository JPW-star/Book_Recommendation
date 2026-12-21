<script setup>
/**
 * CommentSection — 스레드 상세의 댓글 영역: 목록(오래된 순, 더 보기), 작성, 수정·삭제·신고.
 * 상태는 이 컴포넌트에만 있다. 부모는 스레드가 바뀔 때 :key="threadId" 로 새로 만든다.
 *
 * Props
 * - threadId (필수)
 * - isThreadOwner: 보는 사람이 스레드 작성자인지(남의 댓글도 삭제 가능)
 * - threadAuthorId: 스레드 작성자 id('작성자' 표시)
 * Emits: count-change(delta:number), report(comment)
 */
import { computed, ref } from 'vue'

import { getFieldErrors } from '@/api/http'
import { createComment, deleteComment } from '@/api/comments'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import { getCommentPermissions } from '@/components/thread/permissions'
import { useConfirm } from '@/composables/useConfirm'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import CommentForm from './CommentForm.vue'
import CommentItem from './CommentItem.vue'
import CommentSignInPrompt from './CommentSignInPrompt.vue'
import CommentSkeleton from './CommentSkeleton.vue'
import { useCommentList } from './useCommentList'

const props = defineProps({
  threadId: { type: Number, required: true },
  isThreadOwner: { type: Boolean, default: false },
  threadAuthorId: { type: Number, default: null },
})

const emit = defineEmits(['count-change', 'report'])

const auth = useAuthStore()
const toast = useToast()
const confirm = useConfirm()

const { list, comments, total, remaining, add, replace, remove } = useCommentList(
  () => props.threadId,
)

const viewer = computed(() => ({
  isLoggedIn: auth.isLoggedIn,
  isStaff: auth.isStaff,
  meId: auth.me?.id ?? null,
  isThreadOwner: props.isThreadOwner,
}))
const permissionsOf = (comment) => getCommentPermissions(comment, viewer.value)

const firstLoading = computed(() => list.loading.value && !list.loaded.value)

/* ---------- 작성 ---------- */
const draft = ref('')
const submitting = ref(false)
const formError = ref('')

async function create() {
  const content = draft.value.trim()
  if (!content || submitting.value) return
  submitting.value = true
  formError.value = ''
  try {
    const comment = await createComment(props.threadId, { content })
    add(comment)
    draft.value = ''
    emit('count-change', 1)
  } catch (error) {
    const fields = getFieldErrors(error)
    if (fields.content) formError.value = fields.content
    else toast.error(error)
  } finally {
    submitting.value = false
  }
}

/* ---------- 삭제 ---------- */
const deleting = ref(new Set())

async function onDelete(comment) {
  if (deleting.value.has(comment.id)) return
  const ok = await confirm({
    title: '댓글 삭제',
    message: '이 댓글을 삭제할까요? 삭제하면 되돌릴 수 없어요.',
    confirmText: '삭제',
    tone: 'danger',
  })
  if (!ok) return
  deleting.value = new Set(deleting.value).add(comment.id)
  try {
    await deleteComment(comment.id)
    remove(comment.id)
    emit('count-change', -1)
    toast.success('댓글을 삭제했어요.')
  } catch (error) {
    toast.error(error)
  } finally {
    const next = new Set(deleting.value)
    next.delete(comment.id)
    deleting.value = next
  }
}
</script>

<template>
  <section id="comments" class="comments" aria-labelledby="comments-title">
    <h2 id="comments-title" class="comments__title">
      댓글 <span class="comments__count">{{ list.loaded.value ? total : '' }}</span>
    </h2>

    <CommentSkeleton v-if="firstLoading" />

    <EmptyState
      v-else-if="list.error.value && comments.length === 0"
      tone="error"
      compact
      icon="🥀"
      :heading-level="3"
      title="댓글을 불러오지 못했어요"
      :description="list.error.value.message"
    >
      <template #action>
        <BaseButton size="sm" variant="secondary" @click="list.retry">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <p v-else-if="comments.length === 0" class="comments__empty">
      아직 댓글이 없어요. 첫 댓글을 남겨 보세요 🌱
    </p>

    <ul v-else class="comments__list" role="list">
      <li v-for="comment in comments" :key="comment.id" class="comments__item">
        <CommentItem
          :comment="comment"
          :permissions="permissionsOf(comment)"
          :busy="deleting.has(comment.id)"
          :is-thread-author="threadAuthorId !== null && comment.user?.id === threadAuthorId"
          @updated="replace"
          @delete="onDelete"
          @report="emit('report', $event)"
        />
      </li>
    </ul>

    <div
      v-if="list.loaded.value && comments.length > 0 && list.hasMore.value"
      class="comments__more"
    >
      <p v-if="list.error.value" class="comments__more-error" role="alert">
        {{ list.error.value.message }}
      </p>
      <BaseButton
        variant="secondary"
        size="sm"
        :loading="list.loading.value"
        @click="list.error.value ? list.retry() : list.loadMore()"
      >
        {{ list.error.value ? '다시 시도' : `댓글 더 보기 (${remaining})` }}
      </BaseButton>
    </div>

    <div class="comments__compose">
      <CommentForm
        v-if="auth.isLoggedIn"
        v-model="draft"
        label="댓글 작성"
        :submitting="submitting"
        :error="formError"
        @submit="create"
      />
      <CommentSignInPrompt v-else />
    </div>
  </section>
</template>

<style scoped>
.comments {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: var(--sp-8);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
}

.comments__title {
  display: flex;
  align-items: baseline;
  gap: var(--sp-2);
  font-size: var(--fs-20);
}

.comments__count {
  color: var(--garden-600);
  font-variant-numeric: tabular-nums;
}

.comments__empty {
  padding: var(--sp-6) 0;
  text-align: center;
  color: var(--text-muted);
}

.comments__list {
  padding: 0;
  list-style: none;
}

.comments__item + .comments__item {
  border-top: 1px solid var(--warm-200);
}

.comments__more {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
}

.comments__more-error {
  font-size: var(--fs-14);
  color: var(--danger-strong);
}

.comments__compose {
  padding-top: var(--sp-4);
  border-top: 1px solid var(--warm-200);
}

@media (max-width: 768px) {
  .comments {
    padding: var(--sp-5);
    border-radius: var(--radius-lg);
  }
}
</style>
