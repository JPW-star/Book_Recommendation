<script setup>
/**
 * ReportItem — 신고 한 건(관리자 화면). 대상 종류·발췌(스레드로 링크)·대상 작성자·사유·신고자·누적 신고 수.
 *
 * Props
 * - report (필수): {id, target_type, target:{id, title|content, user, is_hidden, thread_id?}, reason, detail,
 *                   reporter, status, created_at, report_count}
 * - busy: 처리 요청 중
 * Emits: hide(report), dismiss(report), unhide(report)
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import Chip from '@/components/common/Chip.vue'
import { REPORT_STATUS } from '@/utils/constants'
import { formatDate, formatRelative, truncate } from '@/utils/format'
import { getReasonLabel } from './reportForm'

const props = defineProps({
  report: { type: Object, required: true },
  busy: { type: Boolean, default: false },
})

const emit = defineEmits(['hide', 'dismiss', 'unhide'])

const target = computed(() => props.report.target ?? {})
const isComment = computed(() => props.report.target_type === 'comment')
const excerpt = computed(() =>
  truncate(target.value.title ?? target.value.content ?? target.value.excerpt ?? '', 160),
)

/** 댓글이면 소속 스레드 id (thread_id | thread{id} | thread(number)) — 없으면 링크 없이 보여 준다. */
const threadId = computed(() => {
  if (!isComment.value) return target.value.id ?? null
  const t = target.value
  return t.thread_id ?? t.thread?.id ?? (typeof t.thread === 'number' ? t.thread : null)
})
const threadTo = computed(() =>
  threadId.value ? { name: 'threadDetail', params: { id: threadId.value } } : null,
)
const profileTo = (user) => (user ? { name: 'profile', params: { username: user.username } } : null)
const isPending = computed(() => props.report.status === 'PENDING')
</script>

<template>
  <article class="report-item" :class="{ 'is-busy': busy }" :aria-busy="busy ? 'true' : undefined">
    <header class="report-item__header">
      <Chip :tone="isComment ? 'info' : 'garden'" size="sm">{{
        isComment ? '댓글' : '스레드'
      }}</Chip>
      <Chip v-if="target.is_hidden" tone="danger" size="sm">
        <template #icon><AppIcon name="eye-off" :size="14" /></template>
        숨김됨
      </Chip>
      <Chip v-if="report.report_count > 1" tone="gold" size="sm">
        누적 신고 {{ report.report_count }}건
      </Chip>
      <Chip v-if="!isPending" size="sm">{{
        REPORT_STATUS[report.status]?.label ?? report.status
      }}</Chip>
      <time
        class="report-item__time"
        :datetime="report.created_at"
        :title="formatDate(report.created_at, { withTime: true })"
      >
        {{ formatRelative(report.created_at) }}
      </time>
    </header>

    <component
      :is="threadTo ? RouterLink : 'p'"
      :to="threadTo ?? undefined"
      class="report-item__excerpt"
    >
      <span class="sr-only">{{ isComment ? '신고된 댓글: ' : '신고된 스레드: ' }}</span>
      {{ excerpt || '(내용 없음)' }}
    </component>

    <dl class="report-item__meta">
      <div>
        <dt>작성자</dt>
        <dd>
          <RouterLink v-if="target.user" :to="profileTo(target.user)">
            {{ target.user.username }}
          </RouterLink>
          <span v-else>알 수 없음</span>
        </dd>
      </div>
      <div>
        <dt>신고 사유</dt>
        <dd class="report-item__reason">{{ getReasonLabel(report.reason) }}</dd>
      </div>
      <div>
        <dt>신고자</dt>
        <dd>
          <RouterLink v-if="report.reporter" :to="profileTo(report.reporter)">
            {{ report.reporter.username }}
          </RouterLink>
          <span v-else>알 수 없음</span>
        </dd>
      </div>
    </dl>
    <p v-if="report.detail" class="report-item__detail">
      <span class="sr-only">신고 내용: </span>{{ report.detail }}
    </p>

    <footer v-if="isPending || target.is_hidden" class="report-item__actions">
      <template v-if="isPending">
        <BaseButton
          v-if="!target.is_hidden"
          variant="danger"
          size="sm"
          :disabled="busy"
          @click="emit('hide', report)"
        >
          <template #icon><AppIcon name="eye-off" :size="16" /></template>
          숨기기
        </BaseButton>
        <BaseButton variant="secondary" size="sm" :disabled="busy" @click="emit('dismiss', report)">
          기각
        </BaseButton>
      </template>
      <BaseButton
        v-if="target.is_hidden"
        variant="ghost"
        size="sm"
        :disabled="busy"
        @click="emit('unhide', report)"
      >
        숨김 해제
      </BaseButton>
    </footer>
  </article>
</template>

<style scoped>
.report-item {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  transition: opacity var(--dur-fast) var(--ease);
}

.report-item.is-busy {
  opacity: 0.6;
}

.report-item__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-2);
}

.report-item__time {
  margin-left: auto;
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.report-item__excerpt {
  display: block;
  padding: var(--sp-3) var(--sp-4);
  color: var(--text-strong);
  text-decoration: none;
  white-space: pre-line;
  overflow-wrap: anywhere;
  background: var(--warm-100);
  border-left: 3px solid var(--warm-400);
  border-radius: var(--radius-sm);
}

a.report-item__excerpt:hover {
  color: var(--text-strong);
  background: var(--garden-50);
  border-left-color: var(--garden-500);
}

.report-item__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2) var(--sp-6);
  margin: 0;
  font-size: var(--fs-14);
}

.report-item__meta > div {
  display: flex;
  gap: var(--sp-2);
}

.report-item__meta dt {
  color: var(--text-muted);
}

.report-item__meta dd {
  margin: 0;
  font-weight: 600;
  color: var(--text-strong);
}

.report-item__reason {
  color: var(--danger-strong);
}

.report-item__detail {
  font-size: var(--fs-14);
  color: var(--text);
  white-space: pre-line;
}

.report-item__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: var(--sp-2);
  padding-top: var(--sp-3);
  border-top: 1px solid var(--warm-200);
}
</style>
