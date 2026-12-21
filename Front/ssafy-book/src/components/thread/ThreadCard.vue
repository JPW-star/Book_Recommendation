<script setup>
/**
 * ThreadCard — 스레드(독서 기록) 카드. 기존 4가지 변형을 대체한다. 카드 전체가 /threads/:id 링크(stretched link)이고,
 * 작성자·책 링크는 그 위 레이어에 있어 따로 누를 수 있다.
 *
 * Props
 * - thread (필수): ThreadList {id, title, excerpt, book: BookMini, user: UserMini, like_count, comment_count, is_liked, created_at}
 * - variant: 'feed'(기본, 발췌·책 미니 카드 포함) | 'compact'(제목·메타만, 사이드바/목록용)
 * - showBook: 책 정보 표시(책 상세 페이지 안에서는 false)
 * - showAuthor: 작성자 표시(프로필 페이지 안에서는 false)
 * - headingLevel: 기본 3
 * staff 응답에만 있는 `is_hidden` 이 true 면 하단에 '숨김' 배지를 보여 준다.
 *
 * Slots: actions(카드 하단 오른쪽 — 링크 위 레이어)
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { getRank } from '@/utils/constants'
import { formatDate, formatNumber, formatRelative } from '@/utils/format'
import AppIcon from '@/components/common/AppIcon.vue'
import BookCover from '@/components/common/BookCover.vue'
import Chip from '@/components/common/Chip.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'

const props = defineProps({
  thread: { type: Object, required: true },
  variant: { type: String, default: 'feed', validator: (v) => ['feed', 'compact'].includes(v) },
  showBook: { type: Boolean, default: true },
  showAuthor: { type: Boolean, default: true },
  headingLevel: { type: Number, default: 3 },
})

const to = computed(() => ({ name: 'threadDetail', params: { id: props.thread.id } }))
const user = computed(() => props.thread.user ?? null)
const book = computed(() => props.thread.book ?? null)
const rank = computed(() => getRank(user.value?.rank))
const profileTo = computed(() =>
  user.value ? { name: 'profile', params: { username: user.value.username } } : null,
)
const bookTo = computed(() =>
  book.value ? { name: 'bookDetail', params: { id: book.value.id } } : null,
)
</script>

<template>
  <article class="thread-card" :class="`thread-card--${variant}`">
    <header v-if="showAuthor && user" class="thread-card__header">
      <UserAvatar
        :username="user.username"
        :rank="user.rank"
        :size="variant === 'compact' ? 'xs' : 'sm'"
        show-rank
      />
      <RouterLink :to="profileTo" class="thread-card__username">{{ user.username }}</RouterLink>
      <span
        v-if="variant === 'feed'"
        class="thread-card__rank"
        :style="{ '--rank-color': rank.color }"
      >
        {{ rank.label }}
      </span>
      <time
        class="thread-card__time"
        :datetime="thread.created_at"
        :title="formatDate(thread.created_at, { withTime: true })"
      >
        {{ formatRelative(thread.created_at) }}
      </time>
    </header>

    <div class="thread-card__main">
      <div class="thread-card__text">
        <component :is="`h${headingLevel}`" class="thread-card__title">
          <RouterLink :to="to" class="thread-card__link">{{ thread.title }}</RouterLink>
        </component>
        <p v-if="variant === 'feed' && thread.excerpt" class="thread-card__excerpt">
          {{ thread.excerpt }}
        </p>
        <p v-if="variant === 'compact' && showBook && book" class="thread-card__book-inline">
          <AppIcon name="book" :size="14" />
          <span class="sr-only">도서: </span>{{ book.title }}
        </p>
      </div>

      <RouterLink
        v-if="variant === 'feed' && showBook && book"
        :to="bookTo"
        class="thread-card__book"
      >
        <BookCover
          class="thread-card__cover"
          :src="book.cover"
          :title="book.title"
          width="44px"
          rounded="sm"
          decorative
        />
        <span class="thread-card__book-text">
          <span class="sr-only">도서: </span>
          <span class="thread-card__book-title">{{ book.title }}</span>
          <span class="thread-card__book-author">{{ book.author }}</span>
        </span>
      </RouterLink>
    </div>

    <footer class="thread-card__footer">
      <Chip
        v-if="thread.is_hidden === true"
        class="thread-card__hidden"
        tone="danger"
        size="sm"
        title="숨김 처리된 글"
      >
        숨김<span class="sr-only"> 처리된 글</span>
      </Chip>
      <span class="thread-card__stat" :class="{ 'is-liked': thread.is_liked }">
        <AppIcon name="heart" :size="16" :filled="thread.is_liked" />
        <span class="sr-only">{{ thread.is_liked ? '내가 좋아요 누름, ' : '' }}좋아요</span>
        {{ formatNumber(thread.like_count, { compact: true }) }}
      </span>
      <span class="thread-card__stat">
        <AppIcon name="comment" :size="16" />
        <span class="sr-only">댓글</span>
        {{ formatNumber(thread.comment_count, { compact: true }) }}
      </span>
      <time v-if="!showAuthor" class="thread-card__time" :datetime="thread.created_at">
        {{ formatRelative(thread.created_at) }}
      </time>
      <div v-if="$slots.actions" class="thread-card__actions">
        <slot name="actions" />
      </div>
    </footer>
  </article>
</template>

<style scoped>
.thread-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  transition:
    box-shadow var(--dur) var(--ease),
    border-color var(--dur) var(--ease),
    transform var(--dur) var(--ease);
}

.thread-card:hover {
  border-color: var(--garden-200);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.thread-card:has(.thread-card__link:focus-visible) {
  box-shadow: var(--focus-ring);
}

.thread-card__link {
  color: inherit;
  text-decoration: none;
}

.thread-card__link:focus-visible {
  box-shadow: none;
}

.thread-card__link::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
}

/* 링크 위 레이어에 올라가는 요소 */
.thread-card__username,
.thread-card__book,
.thread-card__actions,
.thread-card__header :deep(.avatar) {
  position: relative;
  z-index: 1;
}

.thread-card__header {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  min-width: 0;
  font-size: var(--fs-14);
}

.thread-card__username {
  font-weight: 600;
  color: var(--text-strong);
  text-decoration: none;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.thread-card__username:hover {
  color: var(--garden-600);
  text-decoration: underline;
}

.thread-card__rank {
  padding: 0 var(--sp-2);
  font-size: var(--fs-12);
  font-weight: 600;
  line-height: 20px;
  color: var(--rank-color);
  background: color-mix(in srgb, var(--rank-color) 10%, var(--surface));
  border-radius: var(--radius-pill);
  white-space: nowrap;
}

.thread-card__time {
  margin-left: auto;
  flex-shrink: 0;
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.thread-card__main {
  display: flex;
  gap: var(--sp-4);
  align-items: flex-start;
}

.thread-card__text {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.thread-card__title {
  font-size: var(--fs-18);
  line-height: 1.4;
  color: var(--text-strong);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
}

.thread-card:hover .thread-card__title {
  color: var(--garden-600);
}

.thread-card__excerpt {
  font-size: var(--fs-14);
  color: var(--text);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
  white-space: pre-line;
}

.thread-card__book {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  width: 200px;
  flex-shrink: 0;
  padding: var(--sp-2);
  background: var(--warm-100);
  border-radius: var(--radius-md);
  text-decoration: none;
  transition: background-color var(--dur-fast) var(--ease);
}

.thread-card__book:hover {
  background: var(--garden-50);
}

/* 책 제목이 길어 줄바꿈돼도 표지가 44px 아래로 눌리지 않게 */
.thread-card__cover {
  flex-shrink: 0;
}

.thread-card__book-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.thread-card__book-title {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-strong);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
  line-height: 1.4;
}

.thread-card__book-author {
  font-size: var(--fs-12);
  color: var(--text-muted);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.thread-card__book-inline {
  display: flex;
  align-items: center;
  gap: var(--sp-1);
  font-size: var(--fs-12);
  color: var(--text-muted);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.thread-card__footer {
  display: flex;
  align-items: center;
  gap: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.thread-card__stat {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  font-variant-numeric: tabular-nums;
}

.thread-card__stat.is-liked {
  color: var(--rank-r4);
}

.thread-card__actions {
  margin-left: auto;
  display: flex;
  gap: var(--sp-2);
}

/* ---------- compact ---------- */
.thread-card--compact {
  gap: var(--sp-2);
  padding: var(--sp-4);
}

.thread-card--compact .thread-card__title {
  font-size: var(--fs-16);
}

.thread-card--compact .thread-card__footer {
  font-size: var(--fs-12);
  gap: var(--sp-3);
}

@media (max-width: 768px) {
  .thread-card {
    padding: var(--sp-4);
  }

  .thread-card__main {
    flex-direction: column;
  }

  .thread-card__book {
    width: 100%;
  }
}
</style>
