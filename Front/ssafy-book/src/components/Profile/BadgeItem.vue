<template>
  <div class="badge-container">
    <div class="badge-icon" :class="getBadgeClass(badge.badge.code)">
      <img v-if="getBadgeImage(badge.badge.code)" :src="getBadgeImage(badge.badge.code)" class="badge-img" />
      <span v-else class="badge-emoji">{{ getBadgeEmoji(badge.badge.code) }}</span>
    </div>
    <div class="badge-tooltip">
      <div class="tooltip-title">{{ badge.badge.name }}</div>
      <div class="tooltip-description">{{ badge.badge.description }}</div>
      <div class="tooltip-date">{{ formatDate(badge.acquired_at) }}</div>
    </div>
  </div>
</template>

<script setup>
import { defineProps } from 'vue';

// 배지 프리미엄 이미지 임포트
import badgeThread5 from '@/assets/badges/badge_thread_5.png';
import badgeAttendance10 from '@/assets/badges/badge_attendance_10.png';

const props = defineProps({
  badge: Object,
});

// 프리미엄 이미지 매핑
const getBadgeImage = (code) => {
  const imageMap = {
    'THREAD_5': badgeThread5,
    'ATTENDANCE_10': badgeAttendance10,
  };
  return imageMap[code] || null;
};

// 뱃지 코드에 따른 이모지 매핑 (폴백용)
const getBadgeEmoji = (code) => {
  const emojiMap = {
    THREAD_1: '✍️',
    THREAD_5: '📝',
    THREAD_10: '📚',
    THREAD_50: '🏆',
    LIKE_1: '❤️',
    LIKE_10: '💕',
    LIKE_50: '💖',
    LIKE_100: '💝',
    FOLLOWER_1: '👤',
    FOLLOWER_10: '👥',
    FOLLOWER_50: '🌟',
    FOLLOWER_100: '⭐',
    BOOK_1: '📖',
    BOOK_10: '📗',
    BOOK_50: '📘',
    FIRST_LOGIN: '🎉',
    PROFILE_COMPLETE: '✨',
  };
  return emojiMap[code] || '🏅';
};

// 뱃지 코드에 따른 색상 클래스
const getBadgeClass = (code) => {
  if (getBadgeImage(code)) return 'badge-premium';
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
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
  border: 2px solid transparent;
  overflow: hidden;
  background: white;
}

.badge-icon:hover {
  transform: translateY(-5px) scale(1.1);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
}

.badge-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.badge-emoji {
  font-size: 28px;
}

/* 프리미엄 배지 전용 */
.badge-premium {
  border-color: rgba(255, 255, 255, 0.8);
  background: transparent;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

/* 뱃지 종류별 색상 (이모지용) */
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
  background: rgba(30, 48, 36, 0.95);
  color: white;
  padding: 12px 16px;
  border-radius: 12px;
  min-width: 180px;
  max-width: 250px;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  z-index: 100;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.badge-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 8px solid transparent;
  border-top-color: rgba(30, 48, 36, 0.95);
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