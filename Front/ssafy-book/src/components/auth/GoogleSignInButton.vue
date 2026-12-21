<script setup>
/**
 * GoogleSignInButton — "또는" 구분선 + Google Identity Services 버튼(명세 §6.1-5).
 * client id 는 서버 설정(GET /auth/config/)에서 받는다. 서버가 null 을 주거나 요청이 실패하면 아무것도 그리지 않는다.
 * credential 을 받으면 auth.googleLogin → 토스트 → safeRedirect(route.query.redirect) 로 이동한다.
 * 409 email_conflict 등 실패 문구는 버튼 아래 role=alert 상자에 보여 준다.
 * 서버가 503 google_login_disabled 를 주면 버튼을 숨기고 안내 문구만 남긴다(이번 페이지에서는 다시 그리지 않는다).
 *
 * Props
 * - text: 'signin_with' | 'signup_with' | 'continue_with' (GIS 버튼 문구)
 */
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { markGoogleSignInDisabled, useGoogleSignIn } from '@/composables/useGoogleSignIn'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { safeRedirect } from '@/utils/redirect'
import Spinner from '@/components/common/Spinner.vue'
import FormAlert from './FormAlert.vue'
import { GOOGLE_DISABLED_MESSAGE, googleErrorMessage, isGoogleDisabledError } from './formErrors'

const props = defineProps({
  text: {
    type: String,
    default: 'signin_with',
    validator: (v) => ['signin_with', 'signup_with', 'continue_with'].includes(v),
  },
})

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const button = ref(null)
const pending = ref(false)
const errorMessage = ref('')
const loadFailed = ref(false)
/** 서버에서 구글 로그인이 꺼져 있음(503 google_login_disabled) */
const disabled = ref(false)

async function onCredential(credential) {
  if (pending.value) return
  pending.value = true
  errorMessage.value = ''
  try {
    const { user, created } = await auth.googleLogin(credential)
    toast.success(
      created
        ? `환영해요, ${user.username}님! 정원에 첫 씨앗을 심었어요 🌱`
        : `${user.username}님, 다시 만나서 반가워요!`,
    )
    router.replace(safeRedirect(route.query.redirect))
  } catch (err) {
    if (isGoogleDisabledError(err)) {
      disabled.value = true
      errorMessage.value = ''
      markGoogleSignInDisabled()
      window.google?.accounts?.id?.cancel?.()
    } else {
      errorMessage.value = googleErrorMessage(err)
    }
  } finally {
    pending.value = false
  }
}

const { available } = useGoogleSignIn({
  button,
  text: props.text,
  onCredential,
  onError: () => (loadFailed.value = true),
})
</script>

<template>
  <div v-if="available" class="google">
    <div class="google__divider" role="separator" aria-label="또는">
      <span aria-hidden="true">또는</span>
    </div>

    <FormAlert v-if="disabled" tone="info" :message="GOOGLE_DISABLED_MESSAGE" />
    <template v-else>
      <div class="google__slot" :aria-busy="pending ? 'true' : undefined">
        <div ref="button" class="google__button" :class="{ 'is-pending': pending }" />
        <div v-if="pending" class="google__pending">
          <Spinner size="sm" label="구글 계정으로 로그인하는 중" />
          <span aria-hidden="true">구글 계정 확인 중…</span>
        </div>
      </div>

      <p v-if="loadFailed" class="google__note">
        구글 로그인을 불러오지 못했어요. 아이디로 로그인하거나 잠시 후 다시 시도해 주세요.
      </p>
      <FormAlert :message="errorMessage" class="google__alert" />
    </template>
  </div>
</template>

<style scoped>
.google {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  margin-top: var(--sp-6);
}

.google__divider {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--text-muted);
}

.google__divider::before,
.google__divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--warm-300);
}

.google__slot {
  position: relative;
  min-height: 44px;
}

.google__button {
  display: flex;
  justify-content: center;
  width: 100%;
  min-height: 44px;
}

.google__button.is-pending {
  opacity: 0.35;
  pointer-events: none;
}

.google__pending {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text);
}

.google__note {
  margin: 0;
  font-size: var(--fs-12);
  text-align: center;
  color: var(--text-muted);
}
</style>
