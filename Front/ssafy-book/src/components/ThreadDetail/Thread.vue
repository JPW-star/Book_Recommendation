<template>
    <div class="thread-box" v-if="thread">
        <div class="title-section">
            <h3 class="thread-title">{{ thread.title }}
                <p class="thread-user">by. {{ thread.user.username }}</p>
            </h3>
            <form v-if="thread" @submit.prevent="likeThread(thread)">
                <input type="submit" :value="thread.is_liked ? '좋아요 취소' : '좋아요'">
            </form>
        </div>



        <p class="thread-content">{{ thread.content }}</p>
    </div>
</template>

<script setup>
import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

defineProps({
    thread: Object,
})

const likeThread = function (thread) {
    userStore.likeThread(thread)
}
</script>

<style scoped>
:root {
    --garden-primary: #4a7c5a;
    --garden-secondary: #6a9d78;
    --garden-light: #8fb89a;
    --garden-soft: #dce8df;
    --garden-text: #1a2c21;
    --garden-text-light: #3d6a4b;
}

.thread-box {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 28px;
    padding: 32px;
    background: #fff;
    border-radius: 24px;
    border: 1px solid rgba(106, 157, 120, 0.15);
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px rgba(74, 124, 90, 0.08);
    overflow: hidden;
    word-break: keep-all;
}

.thread-box::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 25% 25%, rgba(220, 232, 223, 0.2) 0%, transparent 70%);
    pointer-events: none;
    z-index: 0;
}

.thread-box>* {
    position: relative;
    z-index: 1;
}

.title-section {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 20px;
    margin-bottom: 8px;
}

form {
    flex-shrink: 0;
}

input[type="submit"] {
    position: relative;
    padding: 12px 24px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    color: var(--garden-primary);
    border: 2px solid rgba(106, 157, 120, 0.4);
    border-radius: 20px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.3px;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(74, 124, 90, 0.1);
}

input[type="submit"]::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
    transition: left 0.6s;
}

input[type="submit"]:hover::before {
    left: 100%;
}

input[type="submit"]:hover {
    background: linear-gradient(135deg, var(--garden-primary) 0%, var(--garden-secondary) 100%);
    color: white;
    border-color: var(--garden-primary);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(74, 124, 90, 0.2);
}

input[type="submit"]:active {
    transform: translateY(0);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.15);
}

.thread-title {
    font-size: 32px;
    font-weight: 700;
    color: var(--garden-text);
    margin: 0;
    line-height: 1.4;
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.5px;
    text-shadow: 0 2px 4px rgba(26, 44, 33, 0.1);
    word-break: keep-all;
    flex: 1;
}

.thread-user {
    font-size: 16px;
    color: var(--garden-text-light);
    margin: 0;
    font-weight: 500;
    letter-spacing: 0.2px;
    opacity: 0.8;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 5px;
}

.thread-user::before {
    content: '✍️';
    font-size: 14px;
}

.thread-content {
    font-size: 17px;
    color: var(--garden-text);
    line-height: 1.8;
    margin: 0;
    white-space: pre-wrap;
    word-break: break-word;
    font-weight: 400;
    letter-spacing: 0.1px;
    text-align: justify;
    padding: 20px 0;
    border-top: 1px solid rgba(106, 157, 120, 0.1);
    border-bottom: 1px solid rgba(106, 157, 120, 0.1);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .thread-box {
        padding: 24px;
        gap: 24px;
    }

    .title-section {
        flex-direction: column;
        align-items: stretch;
        gap: 16px;
    }

    .thread-title {
        font-size: 26px;
    }

    .thread-user {
        font-size: 15px;
    }

    .thread-content {
        font-size: 16px;
        line-height: 1.7;
        padding: 16px 0;
    }

    input[type="submit"] {
        padding: 10px 20px;
        font-size: 13px;
    }
}

@media (max-width: 480px) {
    .thread-box {
        padding: 20px;
        gap: 20px;
    }

    .title-section {
        gap: 12px;
    }

    .thread-title {
        font-size: 22px;
        letter-spacing: -0.3px;
    }

    .thread-user {
        font-size: 14px;
    }

    .thread-content {
        font-size: 15px;
        line-height: 1.6;
        padding: 14px 0;
    }

    input[type="submit"] {
        padding: 9px 18px;
        font-size: 12px;
    }
}

@media (max-width: 360px) {
    .thread-box {
        padding: 16px;
        gap: 18px;
    }

    .thread-title {
        font-size: 20px;
    }

    .thread-content {
        font-size: 14px;
    }
}
</style>