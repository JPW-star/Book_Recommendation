<template>
    <div class="delete-account-container">
        <div class="delete-account-card">
            <div class="warning-icon">⚠️</div>
            <h1>회원 탈퇴</h1>

            <div class="guide-section">
                <h2>회원 탈퇴 시 아래 정보는 모두 삭제되며 복구할 수 없습니다.</h2>
                <ul class="delete-list">
                    <li>작성한 모든 스레드</li>
                    <li>댓글 및 활동 기록</li>
                    <li>좋아요한 도서 정보</li>
                    <li>랭킹 및 뱃지 기록</li>
                </ul>
                <p class="warning-text">이 정보들은 탈퇴 후 되돌릴 수 없습니다. 그럼에도 불구하고, 정말로 북 더 가든을 떠나시겠습니까?</p>
            </div>

            <div class="checkbox-section">
                <label class="checkbox-label">
                    <input type="checkbox" v-model="isChecked" class="checkbox-input">
                    <span class="checkbox-text">위 내용을 모두 확인했으며, 회원 탈퇴에 동의합니다.</span>
                </label>
            </div>

            <div class="button-group">
                <button @click="goBack" class="cancel-btn">취소</button>
                <button @click="deleteAccount" class="delete-btn" :disabled="!isChecked"
                    :class="{ 'disabled': !isChecked }">
                    회원 탈퇴
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';

const router = useRouter();
const isChecked = ref(false);
const accountStore = useAccountStore();

const goBack = () => {
    router.go(-1);
};

const deleteAccount = () => {
    if (!isChecked.value) return;
    accountStore.deleteAccount()
};
</script>

<style scoped>
.delete-account-container {
    min-height: 100vh;
    background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px 20px;
}

.delete-account-card {
    background: white;
    border-radius: 24px;
    padding: 50px;
    max-width: 600px;
    width: 100%;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    text-align: center;
}

.warning-icon {
    font-size: 4rem;
    margin-bottom: 20px;
    animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {

    0%,
    100% {
        transform: scale(1);
    }

    50% {
        transform: scale(1.1);
    }
}

h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #dc3545;
    margin: 0 0 30px 0;
}

.guide-section {
    background: #fff5f5;
    border: 2px solid #ffebee;
    border-radius: 16px;
    padding: 30px;
    margin-bottom: 30px;
    text-align: left;
}

.guide-section h2 {
    font-size: 1.2rem;
    font-weight: 600;
    color: #c62828;
    margin: 0 0 20px 0;
    line-height: 1.5;
}

.delete-list {
    list-style: none;
    padding: 0;
    margin: 20px 0;
}

.delete-list li {
    padding: 12px 0;
    padding-left: 30px;
    position: relative;
    color: #555;
    font-size: 1rem;
    line-height: 1.6;
}

.delete-list li:before {
    content: '✗';
    position: absolute;
    left: 0;
    color: #dc3545;
    font-weight: bold;
    font-size: 1.2rem;
}

.warning-text {
    margin: 20px 0 0 0;
    padding: 15px;
    background: white;
    border-left: 4px solid #dc3545;
    color: #333;
    font-size: 0.95rem;
    line-height: 1.6;
    font-weight: 500;
}

.checkbox-section {
    margin: 30px 0;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 12px;
}

.checkbox-label {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    cursor: pointer;
    user-select: none;
}

.checkbox-input {
    width: 20px;
    height: 20px;
    cursor: pointer;
    accent-color: #dc3545;
}

.checkbox-text {
    font-size: 1rem;
    color: #333;
    font-weight: 500;
}

.button-group {
    display: flex;
    gap: 15px;
    margin-top: 30px;
}

.cancel-btn,
.delete-btn {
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
    background: #6c757d;
    color: white;
}

.cancel-btn:hover {
    background: #5a6268;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(108, 117, 125, 0.3);
}

.delete-btn {
    background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(220, 53, 69, 0.3);
}

.delete-btn:not(.disabled):hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(220, 53, 69, 0.4);
}

.delete-btn.disabled {
    background: #e0e0e0;
    color: #999;
    cursor: not-allowed;
    box-shadow: none;
}

.delete-btn:active:not(.disabled) {
    transform: translateY(0);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .delete-account-card {
        padding: 30px 20px;
    }

    h1 {
        font-size: 1.6rem;
    }

    .warning-icon {
        font-size: 3rem;
    }

    .guide-section {
        padding: 20px;
    }

    .guide-section h2 {
        font-size: 1rem;
    }

    .button-group {
        flex-direction: column;
    }

    .cancel-btn,
    .delete-btn {
        width: 100%;
    }

    .checkbox-label {
        flex-direction: column;
        text-align: center;
    }
}
</style>