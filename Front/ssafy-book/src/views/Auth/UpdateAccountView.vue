<template>
    <div class="update-account-container">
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
    background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px 20px;
}

.update-account-card {
    background: white;
    border-radius: 24px;
    padding: 50px;
    max-width: 600px;
    width: 100%;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.header {
    text-align: center;
    margin-bottom: 40px;
}

.header h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #1a1a1a;
    margin: 0 0 10px 0;
}

.subtitle {
    font-size: 1rem;
    color: #666;
    margin: 0;
}

.update-form {
    display: flex;
    flex-direction: column;
    gap: 25px;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.form-group label {
    font-size: 1rem;
    font-weight: 600;
    color: #333;
}

.form-group input {
    padding: 14px 16px;
    font-size: 1rem;
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    transition: all 0.3s ease;
    font-family: inherit;
    background: #fafafa;
}

.form-group input:focus {
    outline: none;
    border-color: #667eea;
    background: white;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.disabled-input {
    background: #f0f0f0 !important;
    color: #999;
    cursor: not-allowed;
}

.field-hint {
    font-size: 0.85rem;
    color: #999;
    margin: 0;
}

.button-group {
    display: flex;
    gap: 15px;
    margin-top: 20px;
}

.cancel-btn,
.submit-btn {
    flex: 1;
    padding: 16px 32px;
    font-size: 1.1rem;
    font-weight: 600;
    border: none;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.cancel-btn {
    background: #f0f0f0;
    color: #666;
}

.cancel-btn:hover {
    background: #e0e0e0;
    transform: translateY(-2px);
}

.submit-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.submit-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.submit-btn:active {
    transform: translateY(0);
}

.danger-zone {
    margin-top: 50px;
    padding-top: 30px;
    border-top: 2px solid #ffe0e0;
    text-align: center;
}

.danger-zone h3 {
    color: #dc3545;
    font-size: 1.2rem;
    margin: 0 0 10px 0;
}

.danger-zone p {
    color: #666;
    font-size: 0.9rem;
    margin: 0 0 20px 0;
}

.delete-account-btn {
    padding: 12px 24px;
    background: white;
    color: #dc3545;
    border: 2px solid #dc3545;
    border-radius: 10px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
}

.delete-account-btn:hover {
    background: #dc3545;
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(220, 53, 69, 0.3);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .update-account-card {
        padding: 30px 20px;
    }

    .header h1 {
        font-size: 1.6rem;
    }

    .button-group {
        flex-direction: column;
    }

    .cancel-btn,
    .submit-btn {
        width: 100%;
    }
}
</style>