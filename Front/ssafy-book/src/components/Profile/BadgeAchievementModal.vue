<template>
  <Transition name="modal-fade">
    <div v-if="userStore.isBadgeModalOpen" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content card-framer">


        <div class="modal-body">
          <div class="achievement-icon-wrapper">
            <div class="icon-glow"></div>
            <div class="achievement-icon" :class="getBadgeClass(userStore.newlyAcquiredBadge?.name)">
              <img v-if="getBadgeImage(userStore.newlyAcquiredBadge?.name)"
                :src="getBadgeImage(userStore.newlyAcquiredBadge?.name)" class="badge-img" />
              <span v-else class="badge-emoji">{{ getBadgeEmoji(userStore.newlyAcquiredBadge?.name) }}</span>
            </div>
          </div>

          <div class="text-content">
            <h2 class="congrats-title">축하합니다!</h2>
            <p class="congrats-subtitle">새로운 지혜의 조각을 발견하셨네요.</p>
            <div class="badge-info">
              <span class="badge-name">{{ userStore.newlyAcquiredBadge?.name }}</span>
              <p class="badge-desc">정원에 당신의 새로운 업적이 심어졌습니다.</p>
            </div>
          </div>

          <button class="confirm-btn" @click="closeModal">
            정원으로 돌아가기
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { useUserStore } from '@/stores/user';

import badgeThread5 from '@/assets/badges/badge_thread_5.png';
import badgeAttendance10 from '@/assets/badges/badge_attendance_10.png';

const userStore = useUserStore();

const closeModal = () => {
  userStore.closeBadgeModal();
};

// Logic copied from BadgeItem.vue for consistency
const getBadgeImage = (code) => {
  const imageMap = {
    'THREAD_5': badgeThread5,
    'ATTENDANCE_10': badgeAttendance10,
  };
  return imageMap[code] || null;
};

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

const getBadgeClass = (code) => {
  if (getBadgeImage(code)) return 'badge-premium';
  if (code?.includes('THREAD')) return 'badge-thread';
  if (code?.includes('LIKE')) return 'badge-like';
  if (code?.includes('FOLLOWER')) return 'badge-follower';
  if (code?.includes('BOOK')) return 'badge-book';
  return 'badge-default';
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(26, 44, 33, 0.4);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 20px;
}

.modal-content {
  background: rgba(255, 255, 255, 0.9);
  width: 100%;
  max-width: 450px;
  border-radius: 32px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.8);
  animation: modalPop 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}



.modal-body {
  position: relative;
  z-index: 1;
  padding: 50px 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.achievement-icon-wrapper {
  position: relative;
  margin-bottom: 30px;
}

.icon-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 120px;
  height: 120px;
  background: radial-gradient(circle, rgba(143, 184, 154, 0.6) 0%, transparent 70%);
  filter: blur(10px);
  animation: pulseGlow 2s ease-in-out infinite;
}

.achievement-icon {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  position: relative;
  z-index: 2;
  border: 4px solid #fff;
}

.badge-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 50%;
}

.badge-emoji {
  font-size: 50px;
}

.congrats-title {
  font-family: 'Playfair Display', serif;
  font-size: 2.2rem;
  font-weight: 800;
  color: #1a2c21;
  margin-bottom: 8px;
}

.congrats-subtitle {
  font-size: 1.1rem;
  color: #4a7c5a;
  margin-bottom: 24px;
  font-weight: 500;
}

.badge-info {
  background: rgba(220, 232, 223, 0.4);
  padding: 20px;
  border-radius: 20px;
  width: 100%;
  margin-bottom: 32px;
  border: 1px solid rgba(143, 184, 154, 0.2);
}

.badge-name {
  display: block;
  font-size: 1.4rem;
  font-weight: 700;
  color: #2f4f3a;
  margin-bottom: 4px;
}

.badge-desc {
  font-size: 0.95rem;
  color: #6a9d78;
  margin: 0;
}

.confirm-btn {
  width: 100%;
  padding: 16px;
  background: linear-gradient(135deg, #4a7c5a 0%, #2f4f3a 100%);
  color: white;
  border: none;
  border-radius: 16px;
  font-size: 1.1rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 16px rgba(47, 79, 58, 0.2);
}

.confirm-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 24px rgba(47, 79, 58, 0.3);
  filter: brightness(1.1);
}

/* Badge specific colors (fallbacks) */
.badge-thread {
  background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);
  border-color: #7dd3fc;
}

.badge-like {
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border-color: #fecaca;
}

.badge-follower {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-color: #bbf7d0;
}

.badge-book {
  background: linear-gradient(135deg, #fefce8 0%, #fef9c3 100%);
  border-color: #fef08a;
}

.badge-premium {
  border-color: #fbbf24;
}

/* Transitions & Animations */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@keyframes modalPop {
  0% {
    transform: scale(0.85);
    opacity: 0;
  }

  100% {
    transform: scale(1);
    opacity: 1;
  }
}

@keyframes pulseGlow {

  0%,
  100% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 0.6;
  }

  50% {
    transform: translate(-50%, -50%) scale(1.2);
    opacity: 0.8;
  }
}

@media (max-width: 480px) {
  .modal-body {
    padding: 40px 24px;
  }

  .congrats-title {
    font-size: 1.8rem;
  }

  .badge-name {
    font-size: 1.2rem;
  }
}
</style>
