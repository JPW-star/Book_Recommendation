<script setup>
/**
 * 앱 셸: 건너뛰기 링크, 고정 헤더, 본문(<main> 이 헤더 높이만큼 내려간다), 푸터, 전역 토스트·확인 대화상자.
 * 로그인 상태에 따라 알림 폴링을 시작/중지하고, 경로가 바뀌면 본문으로 포커스를 옮겨 스크린리더에 새 페이지를 알린다.
 */
import { nextTick, ref, watch } from 'vue'
import { RouterView, useRoute } from 'vue-router'

import ConfirmDialog from '@/components/common/ConfirmDialog.vue'
import ToastHost from '@/components/common/ToastHost.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AchievementModal from '@/components/notification/AchievementModal.vue'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'

const auth = useAuthStore()
const notifications = useNotificationStore()
const route = useRoute()
const main = ref(null)

watch(
  () => auth.isLoggedIn,
  (loggedIn) => {
    if (loggedIn) notifications.start({ initialCount: auth.me?.unread_notifications })
    else notifications.stop()
  },
  { immediate: true },
)

let firstNavigation = true
watch(
  () => route.path,
  async () => {
    if (firstNavigation) {
      firstNavigation = false
      return
    }
    await nextTick()
    if (!main.value?.contains(document.activeElement)) main.value?.focus({ preventScroll: true })
  },
)
</script>

<template>
  <a class="skip-link" href="#main-content">본문으로 건너뛰기</a>
  <AppHeader />
  <main id="main-content" ref="main" class="app-main" tabindex="-1">
    <RouterView />
  </main>
  <AppFooter />
  <ToastHost />
  <ConfirmDialog />
  <AchievementModal v-if="auth.isLoggedIn" />
</template>

<style>
#app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  min-height: 100dvh;
}

.app-main {
  flex: 1;
  padding-top: var(--header-h);
}

.app-main:focus,
.app-main:focus-visible {
  outline: none;
  box-shadow: none;
}
</style>
