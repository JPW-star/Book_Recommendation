<script setup>
/**
 * ThreadArticle — 스레드 본문(책 요약, 제목, 작성자·랭크, 작성/수정일, 읽은 날, 작성자의 별점, 내용).
 * 내용은 텍스트로만 그린다(v-html 없음). 줄바꿈은 white-space 로 보존한다.
 *
 * Props: thread (필수) — ThreadDetail. staff 응답에만 있는 `is_hidden` 이 true 면 제목 위에 '숨김' 배지.
 * Slots: actions — 제목 아래 작성자 줄 오른쪽(좋아요·수정·삭제·신고)
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'
import Chip from '@/components/common/Chip.vue'
import StarRating from '@/components/common/StarRating.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import { getRank } from '@/utils/constants'
import { formatDate, formatRelative } from '@/utils/format'
import ThreadBookSummary from './ThreadBookSummary.vue'

const props = defineProps({
  thread: { type: Object, required: true },
})

const user = computed(() => props.thread.user ?? null)
const rank = computed(() => getRank(user.value?.rank))
const edited = computed(() => {
  const { created_at: created, updated_at: updated } = props.thread
  if (!created || !updated) return false
  return new Date(updated).getTime() - new Date(created).getTime() > 60_000
})
const rating = computed(() => Number(props.thread.my_rating) || 0)
</script>

<template>
  <article class="thread-article" aria-labelledby="thread-title">
    <ThreadBookSummary v-if="thread.book" :book="thread.book" />

    <header class="thread-article__header">
      <p v-if="thread.is_hidden === true" class="thread-article__hidden">
        <Chip tone="danger" size="sm" title="숨김 처리된 글 — 관리자에게만 보여요">
          숨김<span class="sr-only"> 처리된 글 (관리자에게만 보여요)</span>
        </Chip>
      </p>
      <h1 id="thread-title" class="thread-article__title">{{ thread.title }}</h1>

      <div class="thread-article__byline">
        <RouterLink
          v-if="user"
          :to="{ name: 'profile', params: { username: user.username } }"
          class="thread-article__author"
        >
          <UserAvatar :username="user.username" :rank="user.rank" size="md" show-rank />
          <span class="thread-article__author-text">
            <span class="thread-article__username">{{ user.username }}</span>
            <span class="thread-article__rank" :style="{ '--rank-color': rank.color }">
              <span aria-hidden="true">{{ rank.icon }}</span> {{ rank.label }}
            </span>
          </span>
        </RouterLink>
        <div v-if="$slots.actions" class="thread-article__actions">
          <slot name="actions" />
        </div>
      </div>

      <dl class="thread-article__meta">
        <div class="thread-article__meta-item">
          <dt class="sr-only">작성일</dt>
          <dd>
            <time
              :datetime="thread.created_at"
              :title="formatDate(thread.created_at, { withTime: true })"
            >
              {{ formatRelative(thread.created_at) }}
            </time>
            <span v-if="edited" class="thread-article__edited">
              (수정됨
              <time :datetime="thread.updated_at">{{ formatRelative(thread.updated_at) }}</time>)
            </span>
          </dd>
        </div>
        <div v-if="thread.read_date" class="thread-article__meta-item">
          <dt><AppIcon name="calendar" :size="16" /> 읽은 날</dt>
          <dd>
            <time :datetime="thread.read_date">{{ formatDate(thread.read_date) }}</time>
          </dd>
        </div>
        <div v-if="rating > 0" class="thread-article__meta-item">
          <dt>작성자의 별점</dt>
          <dd><StarRating :model-value="rating" size="sm" label="작성자의 별점" show-value /></dd>
        </div>
      </dl>
    </header>

    <div class="thread-article__content">{{ thread.content }}</div>
  </article>
</template>

<style scoped>
.thread-article {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  padding: var(--sp-8);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
}

.thread-article__header {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.thread-article__hidden {
  margin-bottom: calc(var(--sp-2) * -1);
}

.thread-article__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  line-height: 1.35;
  word-break: keep-all;
}

.thread-article__byline {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
}

.thread-article__author {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-3);
  min-width: 0;
  padding: var(--sp-1) var(--sp-3) var(--sp-1) var(--sp-1);
  color: inherit;
  text-decoration: none;
  border-radius: var(--radius-pill);
  transition: background-color var(--dur-fast) var(--ease);
}

.thread-article__author:hover {
  color: inherit;
  background: var(--garden-50);
}

.thread-article__author-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.3;
}

.thread-article__username {
  font-weight: 700;
  color: var(--text-strong);
}

.thread-article__rank {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--rank-color);
}

.thread-article__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-2);
}

.thread-article__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-2) var(--sp-5);
  padding-top: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text-muted);
  border-top: 1px solid var(--warm-200);
}

.thread-article__meta-item {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
}

.thread-article__meta-item dt {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  font-weight: 600;
}

.thread-article__meta-item dd {
  margin: 0;
}

.thread-article__edited {
  margin-left: var(--sp-1);
}

.thread-article__content {
  font-size: var(--fs-18);
  line-height: 1.85;
  color: var(--text-strong);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

@media (max-width: 768px) {
  .thread-article {
    gap: var(--sp-5);
    padding: var(--sp-5);
    border-radius: var(--radius-lg);
  }

  .thread-article__title {
    font-size: var(--fs-24);
  }

  .thread-article__content {
    font-size: var(--fs-16);
  }
}
</style>
