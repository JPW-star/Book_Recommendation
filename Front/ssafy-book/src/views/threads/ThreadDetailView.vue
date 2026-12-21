<script setup>
/**
 * 스레드 상세 (/threads/:id) — 본문, 좋아요(낙관적), 수정·삭제(작성자/staff), 신고, 댓글.
 * 스레드 한 건만 GET /threads/{id}/ 로 불러온다. id 가 바뀌면 이전 스레드와 댓글을 비우고 다시 불러온다.
 * 보는 사람이 바뀌면(로그인·로그아웃·계정 전환) is_liked·is_owner 같은 보는 사람 기준 값을 위해 조용히 다시
 * 불러오고, 댓글 영역도 새로 만든다(댓글의 is_owner).
 * staff 에게는 숨김 글에 is_hidden 이 오므로 '숨김 해제'(POST /moderation/thread/{id}/unhide/)를 보여 준다.
 */
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { unhideContent } from '@/api/moderation'
import { deleteThread, getThread } from '@/api/threads'
import CommentSection from '@/components/comment/CommentSection.vue'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageShell from '@/components/layout/PageShell.vue'
import ReportModal from '@/components/moderation/ReportModal.vue'
import ThreadActions from '@/components/thread/ThreadActions.vue'
import ThreadArticle from '@/components/thread/ThreadArticle.vue'
import ThreadDetailSkeleton from '@/components/thread/ThreadDetailSkeleton.vue'
import ThreadLikeButton from '@/components/thread/ThreadLikeButton.vue'
import { getThreadPermissions } from '@/components/thread/permissions'
import { useThreadLike } from '@/components/thread/useThreadLike'
import { useAsync } from '@/composables/useAsync'
import { useConfirm } from '@/composables/useConfirm'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useRequireAuth } from '@/composables/useRequireAuth'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { formatNumber, truncate } from '@/utils/format'

const props = defineProps({
  id: { type: Number, required: true },
})

const auth = useAuthStore()
const router = useRouter()
const toast = useToast()
const confirm = useConfirm()
const { requireAuth } = useRequireAuth()

const { data: thread, error, execute, reset } = useAsync(() => getThread(props.id))
watch(
  () => props.id,
  () => {
    reset()
    execute()
  },
  { immediate: true },
)
useDocumentTitle(() => thread.value?.title)

/** 보는 사람 id(비로그인 null). 바뀌면 보는 사람 기준 값을 다시 받는다(BookDetail 과 같은 방식). */
const viewerId = computed(() => (auth.isLoggedIn ? (auth.me?.id ?? null) : null))
watch(viewerId, () => {
  if (thread.value || error.value) execute()
})

const notFound = computed(() => error.value?.status === 404)
const permissions = computed(() =>
  getThreadPermissions(thread.value, {
    isLoggedIn: auth.isLoggedIn,
    isStaff: auth.isStaff,
    meId: auth.me?.id ?? null,
  }),
)

/* ---------- 좋아요 ---------- */
const like = useThreadLike(thread, { onError: (e) => toast.error(e) })
function onLike() {
  if (requireAuth('로그인하고 마음에 드는 기록에 좋아요를 남겨 보세요.')) like.toggle()
}

function onCommentCount(delta) {
  if (!thread.value) return
  const next = Math.max(0, (Number(thread.value.comment_count) || 0) + delta)
  thread.value = { ...thread.value, comment_count: next }
}

/* ---------- 삭제 ---------- */
const deleting = ref(false)

/** 삭제 후 갈 곳: 도서 상세에서 들어왔으면 그 책으로, 아니면 커뮤니티 피드로. */
function afterDeleteTarget(target) {
  const back = typeof window !== 'undefined' ? window.history.state?.back : null
  if (typeof back === 'string' && back.startsWith('/books/') && target.book?.id) {
    return { name: 'bookDetail', params: { id: target.book.id } }
  }
  return { name: 'threads' }
}

async function onDelete() {
  const target = thread.value
  if (!target || deleting.value) return
  const ok = await confirm({
    title: '스레드 삭제',
    message: '이 스레드와 달린 댓글이 모두 삭제돼요. 삭제하면 되돌릴 수 없어요.',
    confirmText: '삭제',
    tone: 'danger',
  })
  if (!ok) return
  deleting.value = true
  try {
    await deleteThread(target.id)
    toast.success('스레드를 삭제했어요.')
    router.replace(afterDeleteTarget(target))
  } catch (e) {
    toast.error(e)
  } finally {
    deleting.value = false
  }
}

/* ---------- 숨김 해제(staff) ---------- */
const canUnhide = computed(() => auth.isStaff && thread.value?.is_hidden === true)
const unhiding = ref(false)

async function onUnhide() {
  const target = thread.value
  if (!target || unhiding.value) return
  const ok = await confirm({
    title: '숨김 해제',
    message: '숨김을 해제하면 이 스레드가 다시 모든 사용자에게 보여요.',
    confirmText: '숨김 해제',
  })
  if (!ok) return
  unhiding.value = true
  try {
    const result = await unhideContent('thread', target.id)
    if (thread.value?.id === target.id) {
      thread.value = { ...thread.value, is_hidden: Boolean(result?.is_hidden) }
    }
    toast.success('숨김을 해제했어요. 이제 모든 사용자에게 보여요.')
  } catch (e) {
    toast.error(e)
  } finally {
    unhiding.value = false
  }
}

/* ---------- 신고 ---------- */
const report = ref({ open: false, targetType: 'thread', targetId: 0, excerpt: '' })

function openReport(targetType, target) {
  if (!requireAuth('로그인 후 신고할 수 있어요.')) return
  report.value = {
    open: true,
    targetType,
    targetId: target.id,
    excerpt: targetType === 'thread' ? target.title : truncate(target.content, 120),
  }
}
</script>

<template>
  <PageShell width="narrow">
    <nav class="detail__nav" aria-label="이동">
      <BaseButton variant="ghost" size="sm" :to="{ name: 'threads' }">
        <template #icon><AppIcon name="arrow-left" :size="16" /></template>
        커뮤니티
      </BaseButton>
    </nav>

    <EmptyState
      v-if="notFound"
      icon="🍂"
      title="스레드를 찾을 수 없어요"
      description="삭제되었거나 숨김 처리된 글일 수 있어요."
    >
      <template #action>
        <BaseButton :to="{ name: 'threads' }">커뮤니티로</BaseButton>
        <BaseButton variant="secondary" :to="{ name: 'home' }">홈으로</BaseButton>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="error"
      tone="error"
      icon="🥀"
      title="스레드를 불러오지 못했어요"
      :description="error.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="execute()">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <ThreadDetailSkeleton v-else-if="!thread" />

    <div v-else class="detail">
      <ThreadArticle :thread="thread">
        <template
          v-if="canUnhide || permissions.canEdit || permissions.canDelete || permissions.canReport"
          #actions
        >
          <ThreadActions
            :thread-id="thread.id"
            :permissions="permissions"
            :deleting="deleting"
            :can-unhide="canUnhide"
            :unhiding="unhiding"
            @delete="onDelete"
            @unhide="onUnhide"
            @report="openReport('thread', thread)"
          />
        </template>
      </ThreadArticle>

      <div class="detail__reactions">
        <ThreadLikeButton
          :liked="Boolean(thread.is_liked)"
          :count="Number(thread.like_count) || 0"
          :busy="like.pending.value"
          @toggle="onLike"
        />
        <a href="#comments" class="detail__comment-link">
          <AppIcon name="comment" :size="18" />
          댓글 {{ formatNumber(thread.comment_count) }}
        </a>
      </div>

      <CommentSection
        :key="`${thread.id}-${viewerId}`"
        :thread-id="thread.id"
        :is-thread-owner="permissions.canEdit"
        :thread-author-id="thread.user?.id ?? null"
        @count-change="onCommentCount"
        @report="openReport('comment', $event)"
      />
    </div>

    <ReportModal
      v-model="report.open"
      :target-type="report.targetType"
      :target-id="report.targetId"
      :excerpt="report.excerpt"
    />
  </PageShell>
</template>

<style scoped>
.detail__nav {
  margin-bottom: var(--sp-4);
  margin-left: calc(var(--sp-3) * -1);
}

.detail {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.detail__reactions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--sp-4);
}

.detail__comment-link {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
  min-height: 44px;
  padding: 0 var(--sp-4);
  font-weight: 600;
  color: var(--text-muted);
  text-decoration: none;
  border-radius: var(--radius-pill);
}

.detail__comment-link:hover {
  color: var(--text-strong);
  background: var(--warm-100);
}
</style>
