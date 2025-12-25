<template>
    <div class="update-account-container">
        <!-- Background Elements -->
        <div class="update-bg-elements">
            <div class="bg-circle bg-circle--1"></div>
            <div class="bg-circle bg-circle--2"></div>
        </div>

        <div class="update-account-card">
            <div class="header">
                <h1>회원 정보 수정</h1>
                <p class="subtitle">계정 정보를 안전하게 관리하세요</p>
            </div>

            <form @submit.prevent="updateAccount" class="update-form">
                <div class="form-group">
                    <label for="username">아이디</label>
                    <input type="text" id="username" v-model="username" disabled class="disabled-input">
                    <p class="field-hint">아이디는 변경할 수 없습니다</p>
                </div>

                <div class="form-group">
                    <label for="email">이메일</label>
                    <input type="email" id="email" v-model="email" placeholder="이메일을 입력하세요">
                </div>

                <div class="form-group">
                    <label for="current-password">현재 비밀번호</label>
                    <input type="password" id="current-password" v-model="currentPassword" placeholder="비밀번호 변경 시 입력">
                    <p class="field-hint">비밀번호를 변경하지 않으려면 비워두세요</p>
                </div>

                <div class="form-group" v-if="currentPassword">
                    <label for="new-password">새 비밀번호</label>
                    <input type="password" id="new-password" v-model="newPassword" placeholder="새 비밀번호를 입력하세요" required>
                </div>

                <div class="form-group" v-if="currentPassword">
                    <label for="confirm-password">새 비밀번호 확인</label>
                    <input type="password" id="confirm-password" v-model="confirmPassword"
                        placeholder="새 비밀번호를 다시 입력하세요" required>
                </div>

                <div class="button-group">
                    <button type="button" @click="goBack" class="cancel-btn">취소</button>
                    <button type="submit" class="submit-btn">수정 완료</button>
                </div>
            </form>

            <div class="danger-zone">
                <button @click="goToDelete" class="delete-account-btn">회원 탈퇴</button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';
import axios from 'axios';

const router = useRouter();
const accountStore = useAccountStore();
const userStore = useUserStore();

const username = ref('');
const email = ref('');
const currentPassword = ref('');
const newPassword = ref('');
const confirmPassword = ref('');

onMounted(() => {
    if (!accountStore.isLogin) {
        alert('로그인이 필요합니다.');
        router.push({ name: 'signin' });
        return;
    }

    // 현재 사용자 정보 불러오기
    userStore.getUser();
    if (userStore.user) {
        username.value = userStore.user.username;
        email.value = userStore.user.email || '';
    }
});

const goBack = () => {
    router.go(-1);
};

const goToDelete = () => {
    router.push({ name: 'deleteAccount' });
};

const updateAccount = function () {
    // 비밀번호 변경 시 검증
    if (currentPassword.value) {
        if (!newPassword.value || !confirmPassword.value) {
            alert('새 비밀번호를 입력해주세요.');
            return;
        }
        if (newPassword.value !== confirmPassword.value) {
            alert('새 비밀번호가 일치하지 않습니다.');
            return;
        }
        if (newPassword.value.length < 8) {
            alert('비밀번호는 최소 8자 이상이어야 합니다.');
            return;
        }
    }

    const updateData = {
        email: email.value
    };

    if (currentPassword.value && (newPassword.value === confirmPassword.value)) {
        updateData.password = newPassword.value;
    }

    accountStore.updateAccount(updateData)

    currentPassword.value = '';
    newPassword.value = '';
    confirmPassword.value = '';

    router.push({ name: 'profile', params: { name: username.value } });
};
</script>

<style scoped>
.update-account-container {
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
.update-bg-elements {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 0;
}

.bg-circle {
    position: absolute;
    border-radius: 50%;
    filter: blur(40px);
    opacity: 0.6;
}

.bg-circle--1 {
    width: 400px;
    height: 400px;
    background: #e8dcc6;
    top: -10%;
    right: -5%;
}

.bg-circle--2 {
    width: 300px;
    height: 300px;
    background: #b8d1be;
    bottom: 5%;
    left: -10%;
}

.update-account-card {
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(20px);
    border-radius: 24px;
    padding: 50px;
    max-width: 540px;
    width: 100%;
    box-shadow: 0 20px 60px rgba(47, 79, 58, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.8);
    position: relative;
    z-index: 10;
}

.header {
    text-align: center;
    margin-bottom: 40px;
}

.header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 10px 0;
}

.subtitle {
    font-size: 1rem;
    color: #4a7c5a;
    margin: 0;
}

.update-form {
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
    font-size: 0.95rem;
    font-weight: 600;
    color: #2f4f3a;
    margin-left: 4px;
}

.form-group input {
    width: 100%;
    height: 48px;
    padding: 0 16px;
    font-size: 0.95rem;
    border: 1px solid #dce8df;
    border-radius: 12px;
    transition: all 0.2s ease;
    font-family: inherit;
    background: white;
    color: #1a2c21;
}

.form-group input:focus {
    outline: none;
    border-color: #6a9d78;
    box-shadow: 0 0 0 4px rgba(106, 157, 120, 0.1);
}

.disabled-input {
    background: #f4f7f5 !important;
    color: #8fb89a !important;
    cursor: not-allowed;
    border-color: #e8f5eb !important;
}

.field-hint {
    font-size: 0.8rem;
    color: #8fb89a;
    margin: 0 0 0 4px;
}

.button-group {
    display: flex;
    gap: 12px;
    margin-top: 10px;
}

.cancel-btn,
.submit-btn {
    flex: 1;
    height: 52px;
    font-size: 1rem;
    font-weight: 600;
    border: none;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.cancel-btn {
    background: #f0f5f1;
    color: #4a7c5a;
}

.cancel-btn:hover {
    background: #e0ebe3;
    color: #2f4f3a;
    transform: translateY(-2px);
}

.submit-btn {
    background: linear-gradient(135deg, #5a8c6a 0%, #3d6a4b 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.2);
}

.submit-btn:hover {
    background: linear-gradient(135deg, #669e78 0%, #4a7c5a 100%);
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(47, 79, 58, 0.3);
}

.danger-zone {
    margin-top: 40px;
    padding-top: 30px;
    border-top: 1px solid #e8f5eb;
    text-align: center;
}

.delete-account-btn {
    padding: 10px 20px;
    background: transparent;
    color: #e57373;
    border: 1px solid #e57373;
    border-radius: 10px;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
}

.delete-account-btn:hover {
    background: #fff5f5;
    color: #d32f2f;
    border-color: #d32f2f;
}

@media (max-width: 640px) {
    .update-account-container {
        padding: 100px 20px 60px;
    }

    .update-account-card {
        padding: 32px 24px;
    }

    .header h1 {
        font-size: 1.6rem;
    }

    .button-group {
        flex-direction: column;
    }
}
</style>