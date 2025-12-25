<template>
    <div class="signup-wrapper">
        <div class="signup-bg-elements">
            <div class="bg-circle bg-circle--1"></div>
            <div class="bg-circle bg-circle--2"></div>
        </div>

        <div class="signup-container">
            <div class="signup-card">
                <div class="card-header">
                    <h2 class="title">회원가입</h2>
                    <p class="subtitle">계정을 만들어 새로운 책 여정을 시작하세요.</p>
                </div>

                <form @submit.prevent="signUp" class="signup-form">
                    <div class="form-group">
                        <label>아이디</label>
                        <input type="text" placeholder="아이디를 입력하세요" v-model.trim="username" class="input-field"
                            required>
                    </div>
                    <div class="form-group">
                        <label>비밀번호</label>
                        <input type="password" placeholder="비밀번호 (8자 이상)" v-model.trim="password1" class="input-field"
                            required>
                    </div>
                    <div class="form-group">
                        <label>비밀번호 확인</label>
                        <input type="password" placeholder="비밀번호 확인" v-model.trim="password2" class="input-field"
                            required>
                    </div>
                    <div class="form-group">
                        <label>이메일</label>
                        <input type="email" placeholder="이메일 주소 (선택)" v-model.trim="email" class="input-field">
                    </div>
                    <button type="submit" class="submit-button">가입하기</button>
                </form>

                <div class="divider">
                    <span>OR</span>
                </div>

                <div class="social-buttons">
                    <div id="G_OAuth_btn"></div>
                </div>

                <p class="signin-link">
                    이미 계정이 있으신가요?
                    <RouterLink :to="{ name: 'signin' }">로그인하기</RouterLink>
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { RouterLink, useRouter } from 'vue-router';
import { ref, onMounted } from 'vue';
import { useAccountStore } from '@/stores/accounts';
import axios from 'axios';

const accountStore = useAccountStore()

const username = ref('')
const password1 = ref('')
const password2 = ref('')
const email = ref('')

// 구글 클라이언트 ID (환경변수 또는 직접 입력)
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

const router = useRouter()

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
                <div class="icon-wrapper">
                    <svg viewBox="0 0 24 24" style="width: 20px; height: 20px;">
                        <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4" />
                        <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
                        <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
                        <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
                    </svg>
                </div>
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

const signUp = function () {
    // 입력값 검증
    if (!username.value) {
        alert('아이디를 입력해주세요.');
        return;
    }

    if (!password1.value) {
        alert('비밀번호를 입력해주세요.');
        return;
    }

    if (!password2.value) {
        alert('비밀번호 확인을 입력해주세요.');
        return;
    }

    if (password1.value !== password2.value) {
        alert('비밀번호가 일치하지 않습니다.');
        return;
    }

    if (password1.value.length < 8) {
        alert('비밀번호는 최소 8자 이상이어야 합니다.');
        return;
    }

    const payload = {
        username: username.value,
        password1: password1.value,
        password2: password2.value,
        email: email.value,
    }

    accountStore.signUp(payload)
}
</script>

<style scoped>
.signup-wrapper {
    min-height: 100vh;
    background: linear-gradient(135deg, #fdfcf8 0%, #f3ede0 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 120px 20px 80px;
    position: relative;
    overflow: hidden;
}

/* Background Elements */
.signup-bg-elements {
    position: absolute;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
}

.bg-circle {
    position: absolute;
    border-radius: 50%;
    background: #dce8df;
    opacity: 0.6;
    filter: blur(40px);
}

.bg-circle--1 {
    width: 400px;
    height: 400px;
    top: -10%;
    right: -5%;
    background: #e8dcc6;
}

.bg-circle--2 {
    width: 300px;
    height: 300px;
    bottom: 5%;
    left: -10%;
    background: #b8d1be;
}

.signup-container {
    width: 100%;
    max-width: 480px;
    position: relative;
    z-index: 10;
}

.signup-card {
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(20px);
    border-radius: 24px;
    padding: 48px 40px;
    box-shadow: 0 20px 60px rgba(47, 79, 58, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.8);
}

.card-header {
    text-align: center;
    margin-bottom: 40px;
}

.title {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 12px;
}

.subtitle {
    font-size: 15px;
    color: #4a7c5a;
    margin: 0;
    line-height: 1.5;
}

.signup-form {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.form-group label {
    font-size: 13px;
    font-weight: 600;
    color: #2f4f3a;
    margin-left: 4px;
}

.input-field {
    width: 100%;
    height: 48px;
    padding: 0 16px;
    border-radius: 12px;
    border: 1px solid #dce8df;
    background: white;
    font-size: 15px;
    color: #1a2c21;
    outline: none;
    transition: all 0.2s ease;
}

.input-field:focus {
    border-color: #6a9d78;
    box-shadow: 0 0 0 4px rgba(106, 157, 120, 0.1);
}

.input-field::placeholder {
    color: #a0bca5;
}

.submit-button {
    height: 52px;
    border-radius: 12px;
    border: none;
    background: linear-gradient(135deg, #3d6a4b 0%, #2f4f3a 100%);
    color: #fff;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    margin-top: 12px;
    transition: all 0.2s ease;
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.2);
}

.submit-button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(47, 79, 58, 0.3);
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
}

.divider {
    text-align: center;
    margin: 32px 0;
    position: relative;
    display: flex;
    justify-content: center;
}

.divider::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    right: 0;
    height: 1px;
    background: #e8f5eb;
    z-index: 1;
}

.divider span {
    background: #fff;
    padding: 0 16px;
    color: #8fb89a;
    font-size: 13px;
    font-weight: 500;
    position: relative;
    z-index: 2;
    border-radius: 12px;
    /* To match card bg if transparent, but card is semi-transparent white */
    /* background matches card mostly */
}

.social-buttons {
    margin-bottom: 24px;
}

.signin-link {
    text-align: center;
    font-size: 14px;
    color: #6a9d78;
    margin: 0;
}

.signin-link a {
    color: #2f4f3a;
    text-decoration: none;
    font-weight: 700;
    margin-left: 4px;
    position: relative;
    transition: color 0.2s ease;
}

.signin-link a::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    width: 0%;
    height: 1px;
    background: #2f4f3a;
    transition: width 0.2s ease;
}

.signin-link a:hover {
    color: #1a2c21;
}

.signin-link a:hover::after {
    width: 100%;
}

@media (max-width: 640px) {
    .signup-wrapper {
        padding: 100px 20px 60px;
    }

    .signup-card {
        padding: 32px 24px;
    }

    .title {
        font-size: 24px;
    }
}
</style>

<style>
/* Global styles for dynamically injected Google Button */
#G_OAuth_btn .google-login-btn {
    width: 100%;
    height: 52px;
    border-radius: 12px;
    border: 1px solid #dce8df;
    background: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    cursor: pointer;
    font-size: 15px;
    font-weight: 600;
    transition: all 0.2s ease;
    color: #1a2c21;
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.05);
}

#G_OAuth_btn .google-login-btn:hover {
    background: #f4f7f5;
    border-color: #6a9d78;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(47, 79, 58, 0.1);
}

#G_OAuth_btn .icon-wrapper {
    display: flex;
    align-items: center;
    justify-content: center;
}
</style>