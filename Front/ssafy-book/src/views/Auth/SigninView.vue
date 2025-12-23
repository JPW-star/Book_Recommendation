<template>
    <div class="signin-wrapper">
        <div class="signin-container">
            <div class="signin-card">
                <h2 class="title">로그인</h2>
                <p class="subtitle">다시 돌아오신 것을 환영합니다. 책 여정을 이어가세요.</p>

                <form @submit.prevent="signIn" class="signin-form">
                    <input type="text" placeholder="Username" v-model="username" class="input-field">
                    <input type="password" placeholder="Password" v-model="password" class="input-field">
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
import VueJwtDecode from 'vue-jwt-decode';
import axios from 'axios';

// 구글 클라이언트 ID (환경변수 또는 직접 입력)
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

const accountStore = useAccountStore()
const username = ref('')
const password = ref('')

const googleInit = () => {

    // 구글 SDK 가져오기 (Google Cloud 제품 및 서비스와 상호작용 하기 위한 라이브러리 및 도구)
    const google = window.google

    // SDK 로드 확인
    // 없으면 조기 종료
    if (!google) {
        console.error('Google SDK not loaded')
        return
    }

    // Google 로그인 초기화
    // initialize : OAuth 2.0 클라이언트 설정 초기화
    google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: googleCallback, // 사용자가 로그인 성공했을 때 호출되는 함수
    })

    // renderButton : 지정된 DOM 요소에 "Google로 로그인" 버튼 렌더링
    const container = document.querySelector('.social-buttons');
    const width = container?.offsetWidth || 400
    google.accounts.id.renderButton(
        document.getElementById('G_OAuth_btn'),
        {
            theme: 'outline',
            size: 'large',
            text: 'continue_with',
            width
        }
    )
}


const googleCallback = async function (res) {

    try {
        // res.credential = JWT 형식의 ID Token
        googleUser.value = VueJwtDecode.decode(res.credential)

        // Django 백엔드로 구글 토큰 전송
        const response = await axios.post('http://127.0.0.1:8000/api/v1/accounts/google/login/', {
            token: res.credential,
            email: googleUser.value.email,
            name: googleUser.value.name,
            picture: googleUser.value.picture
        })

        // 백엔드에서 받은 토큰 저장
        if (response.data.key || response.data.token) {
            accountStore.token = response.data.key || response.data.token

            // 로그인 성공하면 메인화면으로 이동
            accountStore.router.push({ name: 'main' })
        }
    } catch (error) {
        console.error('Google login error:', error)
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