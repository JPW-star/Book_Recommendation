<template>
  <div class="badge-container">
    <div class="badge-icon" :class="getBadgeClass(badge.badge.code)">
      <span class="badge-emoji">{{ getBadgeEmoji(badge.badge.code) }}</span>
    </div>
    <div class="badge-tooltip">
      <div class="tooltip-title">{{ badge.badge.name }}</div>
      <div class="tooltip-description">{{ badge.badge.description }}</div>
      <div class="tooltip-date">🗓️ {{ formatDate(badge.acquired_at) }}</div>
    </div>
  </div>
</template>

<script setup>
import { defineProps } from 'vue';

const props = defineProps({
  badge: Object,
});

// 뱃지 코드에 따른 이모지 매핑
const getBadgeEmoji = (code) => {
  const emojiMap = {
    // 쓰레드 관련
    THREAD_1: '✍️',
    THREAD_5: '📝',
    THREAD_10: '📚',
    THREAD_50: '🏆',
    // 좋아요 관련
    LIKE_1: '❤️',
    LIKE_10: '💕',
    LIKE_50: '💖',
    LIKE_100: '💝',
    // 팔로우 관련
    FOLLOWER_1: '👤',
    FOLLOWER_10: '👥',
    FOLLOWER_50: '🌟',
    FOLLOWER_100: '⭐',
    // 책 관련
    BOOK_1: '📖',
    BOOK_10: '📗',
    BOOK_50: '📘',
    // 기타
    FIRST_LOGIN: '🎉',
    PROFILE_COMPLETE: '✨',
  };
  return emojiMap[code] || '🏅';
};

// 뱃지 코드에 따른 색상 클래스
const getBadgeClass = (code) => {
  if (code?.includes('THREAD')) return 'badge-thread';
  if (code?.includes('LIKE')) return 'badge-like';
  if (code?.includes('FOLLOWER')) return 'badge-follower';
  if (code?.includes('BOOK')) return 'badge-book';
  return 'badge-default';
};

// 날짜 포맷팅
const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
};
</script>

<style scoped>
.badge-container {
  position: relative;
  display: inline-block;
  cursor: pointer;
}

.badge-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
  border: 3px solid transparent;
}

.badge-icon:hover {
  transform: scale(1.15) rotate(5deg);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
}

.badge-emoji {
  font-size: 28px;
}

/* 뱃지 종류별 색상 */
.badge-thread {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #8b5cf6;
}

.badge-like {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-color: #ec4899;
}

.badge-follower {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-color: #06b6d4;
}

.badge-book {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  border-color: #10b981;
}

.badge-default {
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  border-color: #f59e0b;
}

/* 툴팁 스타일 */
.badge-tooltip {
  position: absolute;
  bottom: calc(100% + 12px);
  left: 50%;
  transform: translateX(-50%);
  background: rgba(30, 30, 30, 0.95);
  color: white;
  padding: 12px 16px;
  border-radius: 12px;
  min-width: 180px;
  max-width: 250px;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  z-index: 100;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.badge-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 8px solid transparent;
  border-top-color: rgba(30, 30, 30, 0.95);
}

.badge-container:hover .badge-tooltip {
  opacity: 1;
  visibility: visible;
  bottom: calc(100% + 16px);
}

.tooltip-title {
  font-weight: 700;
  font-size: 14px;
  margin-bottom: 6px;
  color: #fff;
}

.tooltip-description {
  font-size: 12px;
  color: #d1d5db;
  margin-bottom: 8px;
  line-height: 1.4;
}

.tooltip-date {
  font-size: 11px;
  color: #9ca3af;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}
</style>