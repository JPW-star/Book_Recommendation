<template>
    <div class="signin-wrapper">
        <div class="signin-container">
            <div class="signin-card">
                <h2 class="title">로그인</h2>
                <p class="subtitle">다시 돌아오신 것을 환영합니다. 책 여정을 이어가세요.</p>

                <form @submit.prevent="signIn" class="signin-form">
                    <input type="text" placeholder="Username" v-model.trim="username" class="input-field">
                    <input type="password" placeholder="Password" v-model.trim="password" class="input-field">
                    <RouterLink :to="{ name: 'main' }" class="forgot-password">Forgot Password?</RouterLink>
                    <button type="submit" class="login-button">Login</button>
                </form>

                <div class="divider">OR</div>

                <div class="social-buttons">
                    <div id="G_OAuth_btn"></div>
                </div>

                <p class="signup-link">
                    Don't have an account?
                    <RouterLink :to="{ name: 'signup' }">Sign Up</RouterLink>
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { ref, onMounted } from 'vue'
import { useAccountStore } from '@/stores/accounts';
import { useRouter } from 'vue-router';
import axios from 'axios';

// 구글 클라이언트 ID (환경변수 또는 직접 입력)
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

const accountStore = useAccountStore()
const router = useRouter()
const username = ref('')
const password = ref('')

const googleInit = () => {
    // 구글 SDK 가져오기 (Google Cloud 제품 및 서비스와 상호작용 하기 위한 라이브러리 및 도구)
    const google = window.google

    // SDK 로드 확인
    if (!google) {
        console.error('Google SDK not loaded')
        return
    }

    // Authorization Code Flow로 변경
    // OAuth 2.0 Code Client 초기화
    const client = google.accounts.oauth2.initCodeClient({
        client_id: GOOGLE_CLIENT_ID,
        scope: 'email profile openid',
        ux_mode: 'popup', // 또는 'redirect'
        callback: googleCallback, // Authorization Code를 받을 콜백
    })

    // 버튼 클릭 시 구글 로그인 팝업 열기
    const btn = document.getElementById('G_OAuth_btn')
    if (btn) {
        btn.innerHTML = `
            <button type="button" class="google-login-btn">
                <svg viewBox="0 0 24 24" style="width: 18px; height: 18px;">
                    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4" />
                    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
                    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
                    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
                </svg>
                <span>Google 계정으로 계속하기</span>
            </button>
        `
        btn.querySelector('button').addEventListener('click', () => {
            client.requestCode() // Authorization Code 요청
        })
    }
}

const googleCallback = async function (response) {
    console.log('Google Authorization Code Response:', response)
    console.log('Client ID:', import.meta.env.VITE_GOOGLE_CLIENT_ID)

    try {
        // Authorization Code를 백엔드로 전송
        const result = await axios.post('http://127.0.0.1:8000/api/v1/accounts/google/login/', {
            code: response.code, // Authorization Code
        })

        console.log('Backend response:', result.data)

        // 백엔드에서 받은 토큰 저장
        if (result.data.key || result.data.token) {
            accountStore.token = result.data.key || result.data.token
            router.push({ name: 'main' })
        }
    } catch (error) {
        console.error('Google login error:', error)
        alert('구글 로그인에 실패했습니다. 백엔드 설정을 확인해주세요.')
    }
}

onMounted(() => {
    googleInit()
})

const signIn = function () {
    const payload = {
        username: username.value,
        password: password.value,
    }
    accountStore.signIn(payload)
}
</script>

<style scoped>
.signin-wrapper {
    /* min-height: 100vh; */
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 50px 20px;
}

.signin-container {
    width: 80%;
    max-width: 1440px;
}

.signin-card {
    background: #fff;
    border-radius: 24px;
    padding: 60px 40px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.title {
    font-size: 32px;
    font-weight: 700;
    color: #1b1b1b;
    margin: 0 0 12px;
    text-align: center;
}

.subtitle {
    font-size: 15px;
    color: #999;
    margin: 0 0 36px;
    text-align: center;
    line-height: 1.5;
}

.signin-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.input-field {
    width: 100%;
    height: 48px;
    padding: 0 20px;
    border-radius: 999px;
    border: 1px solid #e5e5e5;
    background: #fff;
    font-size: 15px;
    outline: none;
    transition: all 200ms ease;
}

.input-field:focus {
    border-color: #667eea;
    box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.input-field::placeholder {
    color: #bbb;
}

.forgot-password {
    align-self: flex-end;
    font-size: 14px;
    color: #667eea;
    text-decoration: none;
    margin-top: 8px;
    transition: color 200ms ease;
}

.forgot-password:hover {
    color: #764ba2;
}

.login-button {
    height: 48px;
    border-radius: 999px;
    border: none;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    margin-top: 12px;
    transition: all 200ms ease;
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

.login-button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(102, 126, 234, 0.4);
}

.divider {
    text-align: center;
    font-size: 14px;
    color: #ccc;
    margin: 32px 0;
    position: relative;
}

.divider::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    right: 0;
    height: 1px;
    background: #e5e5e5;
    z-index: 1;
}

.divider {
    position: relative;
    z-index: 2;
}

.social-buttons {
    display: flex;
    gap: 12px;
    margin-bottom: 24px;
    width: 100%;
}

#G_OAuth_btn {
    width: 100%;
}

#G_OAuth_btn .google-login-btn {
    width: 100%;
    height: 44px;
    border-radius: 999px;
    border: 1px solid #e5e5e5;
    background: #f8f8f8;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    transition: all 200ms ease;
    color: #3c4043;
}

#G_OAuth_btn .google-login-btn:hover {
    background: #f0f0f0;
    border-color: #d5d5d5;
}

#G_OAuth_btn iframe {
    width: 100% !important;
    max-width: 100%;
    border-radius: 999px;
}

.social-btn {
    flex: 1;
    height: 44px;
    border-radius: 999px;
    border: 1px solid #e5e5e5;
    background: #f8f8f8;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    transition: all 200ms ease;
}

.social-btn:hover {
    background: #f0f0f0;
    border-color: #d5d5d5;
}

.social-btn svg {
    width: 18px;
    height: 18px;
}

.google-btn {
    color: #3c4043;
}

.facebook-btn {
    color: #1877f2;
}

.signup-link {
    text-align: center;
    font-size: 14px;
    color: #666;
    margin: 0;
}

.signup-link a {
    color: #667eea;
    text-decoration: none;
    font-weight: 600;
    transition: color 200ms ease;
}

.signup-link a:hover {
    color: #764ba2;
}

@media (max-width: 640px) {
    .signin-card {
        padding: 40px 24px;
    }

    .title {
        font-size: 24px;
    }

    .subtitle {
        font-size: 14px;
    }

    .input-field,
    .login-button {
        height: 44px;
        font-size: 14px;
    }
}
</style>