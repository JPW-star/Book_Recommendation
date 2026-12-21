<script setup>
/**
 * CommentItem — 댓글 하나. 작성자는 그 자리에서 수정(PATCH /comments/{id}/)할 수 있다.
 * 삭제·신고는 부모(CommentSection)가 확인 후 처리한다. 버튼 노출은 permissions 로 정한다.
 *
 * Props
 * - comment (필수): CommentOut
 * - permissions: {canEdit, canDelete, canReport}
 * - busy: 삭제 요청 중
 * - isThreadAuthor: 댓글 작성자가 스레드 작성자면 '작성자' 표시
 * - unhiding: 숨김 해제 요청 중
 * staff 응답에만 있는 `is_hidden` 이 true 면 '숨김' 배지와 '숨김 해제' 버튼(unhide)을 보여 준다.
 * Emits: updated(CommentOut), delete(comment), report(comment), unhide(comment)
 */
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { getFieldErrors } from '@/api/http'
import { updateComment } from '@/api/comments'
import BaseButton from '@/components/common/BaseButton.vue'
import Chip from '@/components/common/Chip.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import { useToast } from '@/composables/useToast'
import { getRank } from '@/utils/constants'
import { formatDate, formatRelative } from '@/utils/format'
import CommentForm from './CommentForm.vue'

const props = defineProps({
  comment: { type: Object, required: true },
  permissions: {
    type: Object,
    default: () => ({ canEdit: false, canDelete: false, canReport: false }),
  },
  busy: { type: Boolean, default: false },
  isThreadAuthor: { type: Boolean, default: false },
  unhiding: { type: Boolean, default: false },
})

const emit = defineEmits(['updated', 'delete', 'report', 'unhide'])

/** staff 응답에만 is_hidden 키가 있다. */
const isHidden = computed(() => props.comment.is_hidden === true)

const toast = useToast()

const user = computed(() => props.comment.user ?? { username: '알 수 없음' })
const rank = computed(() => getRank(user.value.rank))
const edited = computed(() => {
  const { created_at: created, updated_at: updated } = props.comment
  return Boolean(created && updated) && new Date(updated) - new Date(created) > 60_000
})

const editing = ref(false)
const draft = ref('')
const saving = ref(false)
const editError = ref('')

function startEdit() {
  draft.value = props.comment.content
  editError.value = ''
  editing.value = true
}

function cancelEdit() {
  editing.value = false
}

async function save() {
  const content = draft.value.trim()
  if (!content || saving.value) return
  if (content === props.comment.content) {
    editing.value = false
    return
  }
  saving.value = true
  editError.value = ''
  try {
    const updated = await updateComment(props.comment.id, { content })
    emit('updated', { ...props.comment, ...updated })
    editing.value = false
    toast.success('댓글을 수정했어요.')
  } catch (error) {
    const fields = getFieldErrors(error)
    if (fields.content) editError.value = fields.content
    else toast.error(error)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <article class="comment" :class="{ 'is-busy': busy }" :aria-busy="busy ? 'true' : undefined">
    <UserAvatar :username="user.username" :rank="user.rank" size="sm" show-rank />
    <div class="comment__body">
      <header class="comment__header">
        <RouterLink
          v-if="user.id"
          :to="{ name: 'profile', params: { username: user.username } }"
          class="comment__username"
        >
          {{ user.username }}
        </RouterLink>
        <span v-else class="comment__username">{{ user.username }}</span>
        <span class="comment__rank" :style="{ '--rank-color': rank.color }">{{ rank.label }}</span>
        <span v-if="isThreadAuthor" class="comment__author-badge">작성자</span>
        <time
          class="comment__time"
          :datetime="comment.created_at"
          :title="formatDate(comment.created_at, { withTime: true })"
        >
          {{ formatRelative(comment.created_at) }}
        </time>
        <span v-if="edited" class="comment__edited">수정됨</span>
        <Chip v-if="isHidden" tone="danger" size="sm" title="숨김 처리된 댓글">
          숨김<span class="sr-only"> 처리된 댓글</span>
        </Chip>
      </header>

      <CommentForm
        v-if="editing"
        v-model="draft"
        mode="edit"
        label="댓글 수정"
        :submitting="saving"
        :error="editError"
        autofocus
        @submit="save"
        @cancel="cancelEdit"
      />
      <p v-else class="comment__content">{{ comment.content }}</p>

      <div
        v-if="
          !editing &&
          (isHidden || permissions.canEdit || permissions.canDelete || permissions.canReport)
        "
        class="comment__actions"
      >
        <BaseButton
          v-if="isHidden"
          variant="secondary"
          size="sm"
          :loading="unhiding"
          @click="emit('unhide', comment)"
        >
          숨김 해제
        </BaseButton>
        <BaseButton v-if="permissions.canEdit" variant="ghost" size="sm" @click="startEdit">
          수정
        </BaseButton>
        <BaseButton
          v-if="permissions.canDelete"
          variant="ghost"
          size="sm"
          class="comment__delete"
          :loading="busy"
          @click="emit('delete', comment)"
        >
          삭제
        </BaseButton>
        <BaseButton
          v-if="permissions.canReport"
          variant="ghost"
          size="sm"
          @click="emit('report', comment)"
        >
          신고
        </BaseButton>
      </div>
    </div>
  </article>
</template>

<style scoped>
.comment {
  display: flex;
  gap: var(--sp-3);
  padding: var(--sp-4) 0;
  transition: opacity var(--dur-fast) var(--ease);
}

.comment.is-busy {
  opacity: 0.6;
}

.comment__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
}

.comment__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-1) var(--sp-2);
  font-size: var(--fs-14);
}

.comment__username {
  font-weight: 700;
  color: var(--text-strong);
  text-decoration: none;
}

a.comment__username:hover {
  color: var(--garden-600);
  text-decoration: underline;
}

.comment__rank {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--rank-color);
}

.comment__author-badge {
  padding: 0 var(--sp-2);
  font-size: var(--fs-12);
  font-weight: 600;
  line-height: 20px;
  color: var(--garden-700);
  background: var(--garden-50);
  border: 1px solid var(--garden-200);
  border-radius: var(--radius-pill);
}

.comment__time,
.comment__edited {
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.comment__content {
  color: var(--text-strong);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.comment__actions {
  display: flex;
  gap: var(--sp-1);
  margin-left: calc(var(--sp-3) * -1);
}

.comment__actions :deep(.btn) {
  color: var(--text-muted);
}

.comment__actions :deep(.comment__delete:hover) {
  color: var(--danger-strong);
}
</style>
