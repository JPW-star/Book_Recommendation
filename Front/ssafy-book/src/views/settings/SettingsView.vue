<script setup>
/**
 * 설정 (명세 §6.2, requiresAuth) — 프로필·관심 장르 / 비밀번호 / 회원 탈퇴.
 * 앵커 섹션 + 1024px 이상에서 고정 사이드 메뉴. 프로필에 저장하지 않은 변경이 있으면 이탈을 확인한다.
 * 메뉴의 현재 위치(aria-current)는 스크롤을 따라가고(useSectionSpy), 메뉴를 누르면 바로 그 항목으로 바뀐다.
 */
import { computed, nextTick, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useToast } from '@/composables/useToast'
import { useUnsavedChangesGuard } from '@/composables/useUnsavedChangesGuard'
import { useAuthStore } from '@/stores/auth'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
import DeleteAccountSection from '@/components/settings/DeleteAccountSection.vue'
import PasswordChangeForm from '@/components/settings/PasswordChangeForm.vue'
import ProfileSettingsForm from '@/components/settings/ProfileSettingsForm.vue'
import SettingsSection from '@/components/settings/SettingsSection.vue'
import { useSectionSpy } from '@/components/settings/useSectionSpy'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const SECTIONS = [
  { id: 'settings-profile', label: '프로필', icon: 'user' },
  { id: 'settings-password', label: '비밀번호', icon: 'shield' },
  { id: 'settings-account', label: '회원 탈퇴', icon: 'logout' },
]

const SECTION_IDS = SECTIONS.map((s) => s.id)

const me = computed(() => auth.me)
const profileDirty = ref(false)

const root = ref(null)
const { activeId, activate } = useSectionSpy(SECTION_IDS, {
  container: root,
  initial: route.hash.slice(1),
})
// 뒤로 가기 등으로 해시가 바뀌면 그 섹션으로 표시한다.
watch(
  () => route.hash,
  (hash) => activate(hash.slice(1)),
)

const { allowLeave } = useUnsavedChangesGuard(() => profileDirty.value, {
  title: '저장하지 않은 변경 사항이 있어요',
  message: '페이지를 떠나면 프로필 변경 내용이 사라져요. 그래도 나갈까요?',
})

async function goToSection(id) {
  activate(id)
  await nextTick()
  document.getElementById(id)?.focus({ preventScroll: true })
}

async function onDeleted() {
  allowLeave()
  await auth.logout()
  toast.success('탈퇴가 완료됐어요. 그동안 정원을 함께 가꿔 주셔서 고마워요.')
  router.replace({ name: 'home' })
}
</script>

<template>
  <PageShell>
    <PageHeader title="설정" description="프로필과 계정을 관리해요." />

    <div v-if="me" ref="root" class="settings">
      <nav class="settings__nav" aria-label="설정 메뉴">
        <ul class="settings__nav-list list-reset">
          <li v-for="section in SECTIONS" :key="section.id">
            <RouterLink
              :to="{ hash: `#${section.id}` }"
              class="settings__nav-link"
              :aria-current="activeId === section.id ? 'location' : 'false'"
              @click="goToSection(section.id)"
            >
              <AppIcon :name="section.icon" :size="18" />
              {{ section.label }}
            </RouterLink>
          </li>
        </ul>
        <BaseButton
          class="settings__profile-link"
          variant="subtle"
          size="sm"
          :to="{ name: 'profile', params: { username: me.username } }"
        >
          내 프로필 보기
        </BaseButton>
      </nav>

      <div class="settings__content">
        <SettingsSection
          id="settings-profile"
          title="프로필"
          description="다른 독자에게 보이는 소개와 AI 추천에 쓰이는 관심 장르예요. 이메일은 나만 볼 수 있어요."
        >
          <ProfileSettingsForm v-model:dirty="profileDirty" />
        </SettingsSection>

        <SettingsSection id="settings-password" title="비밀번호">
          <PasswordChangeForm v-if="me.has_password !== false" />
          <p v-else class="settings__note">
            <AppIcon name="info" :size="18" />
            구글 계정으로 가입해 비밀번호가 없어요. 로그인은 구글 계정으로 해 주세요.
          </p>
        </SettingsSection>

        <SettingsSection
          id="settings-account"
          title="회원 탈퇴"
          description="탈퇴하면 되돌릴 수 없으니 신중하게 결정해 주세요."
          tone="danger"
        >
          <DeleteAccountSection @deleted="onDeleted" />
        </SettingsSection>
      </div>
    </div>
  </PageShell>
</template>

<style scoped>
.settings {
  display: grid;
  grid-template-columns: 200px minmax(0, 1fr);
  gap: var(--sp-8);
  align-items: start;
}

.settings__nav {
  position: sticky;
  top: calc(var(--header-h) + var(--sp-6));
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.settings__nav-list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
}

.settings__nav-link {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  min-height: 44px;
  padding: 0 var(--sp-4);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text);
  text-decoration: none;
  white-space: nowrap;
  border-radius: var(--radius-md);
  transition: background-color var(--dur-fast) var(--ease);
}

.settings__nav-link:hover {
  background: var(--garden-50);
  color: var(--garden-800);
}

.settings__nav-link[aria-current='location'] {
  background: var(--garden-100);
  color: var(--garden-800);
}

.settings__content {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  max-width: 760px;
}

.settings__note {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-2);
  margin: 0;
  padding: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text);
  background: var(--garden-50);
  border-radius: var(--radius-md);
}

@media (max-width: 1024px) {
  .settings {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--sp-5);
  }

  .settings__nav {
    position: static;
    flex-direction: row;
    align-items: center;
    flex-wrap: wrap;
  }

  .settings__nav-list {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .settings__nav-link {
    min-height: 40px;
    background: var(--warm-100);
    border-radius: var(--radius-pill);
  }

  .settings__profile-link {
    margin-left: auto;
  }

  .settings__content {
    max-width: none;
  }
}

@media (max-width: 480px) {
  .settings__profile-link {
    display: none;
  }
}
</style>
