<template>
    <div class="thread-box">
        <RouterLink :to="{ name: 'threadDetail', params: { bookId: thread.book.id, threadId: thread.id } }"
            class="thread-link">
            <div class="thread-content">
                <div class="thread-icon">{{ randomIcon }}</div>
                <div class="thread-info">
                    <h2 class="thread-title">{{ thread.title }}</h2>
                    <div class="thread-meta">
                        <span class="author-icon">👤</span>
                        <span class="thread-author">{{ thread.user.username }}</span>
                    </div>
                </div>
                <div class="thread-date">
                    <span class="date-icon">📅</span>
                    <span class="date-text">{{ thread.created_at.slice(0, 10) }}</span>
                </div>
            </div>
        </RouterLink>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const icons = ['🐣', '📎', '🌱', '📖']

const randomIcon = ref('')

// 컴포넌트 로드될 때 한 번 랜덤 선택
onMounted(() => {
    const index = Math.floor(Math.random() * icons.length)
    randomIcon.value = icons[index]
})

defineProps({
    thread: Object
})

</script>

<style scoped>
.thread-box {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 250, 248, 0.9) 100%);
    border-radius: 16px;
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 16px rgba(74, 124, 90, 0.08);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    overflow: hidden;
    position: relative;
    word-break: keep-all;
}

.thread-box:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(74, 124, 90, 0.12);
    border-color: rgba(106, 157, 120, 0.4);
}

.thread-box::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 20%, rgba(220, 232, 223, 0.1) 0%, transparent 60%),
        radial-gradient(circle at 80% 80%, rgba(184, 209, 190, 0.1) 0%, transparent 60%);
    pointer-events: none;
    z-index: 1;
}

/* 링크 */
.thread-link {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px 24px;
    text-decoration: none;
    color: inherit;
    position: relative;
    z-index: 2;
}

/* 콘텐츠 */
.thread-content {
    display: flex;
    align-items: center;
    gap: 16px;
    flex: 1;
}

.thread-icon {
    font-size: 24px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.6) 0%, rgba(184, 209, 190, 0.6) 100%);
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(106, 157, 120, 0.3);
    filter: drop-shadow(0 2px 4px rgba(74, 124, 90, 0.2));
    transition: all 0.3s ease;
}

.thread-box:hover .thread-icon {
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    border-color: rgba(106, 157, 120, 0.5);
    transform: scale(1.05);
}

/* 정보 섹션 */
.thread-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.thread-title {
    font-size: 18px;
    font-weight: 700;
    color: #1a2c21;
    margin: 0;
    font-family: 'Playfair Display', serif;
    line-height: 1.3;
    transition: color 0.3s ease;
}

.thread-box:hover .thread-title {
    color: #4a7c5a;
}

.thread-meta {
    display: flex;
    align-items: center;
    gap: 8px;
}

.author-icon {
    font-size: 14px;
    opacity: 0.8;
}

.thread-author {
    font-size: 14px;
    color: #3d6a4b;
    font-weight: 600;
}

/* 날짜 섹션 */
.thread-date {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 12px;
    background: rgba(220, 232, 223, 0.3);
    border-radius: 8px;
    border: 1px solid rgba(106, 157, 120, 0.2);
    min-width: 100px;
}

.date-icon {
    font-size: 16px;
}

.date-text {
    font-size: 12px;
    color: #4a7c5a;
    font-weight: 600;
    margin: 0;
    text-align: center;
    line-height: 1.2;
}

/* 화살표 */
.thread-arrow {
    font-size: 18px;
    color: #6a9d78;
    margin-left: 16px;
    transition: all 0.3s ease;
}

.thread-box:hover .thread-arrow {
    color: #4a7c5a;
    transform: translateX(4px);
}

/* 반응형 */
@media (max-width: 768px) {
    .thread-link {
        padding: 16px 20px;
    }

    .thread-content {
        gap: 12px;
    }

    .thread-icon {
        width: 40px;
        height: 40px;
        font-size: 20px;
    }

    .thread-title {
        font-size: 16px;
    }

    .thread-author {
        font-size: 13px;
    }

    .thread-date {
        min-width: 80px;
        padding: 10px;
    }

    .date-text {
        font-size: 11px;
    }

    .thread-arrow {
        font-size: 16px;
        margin-left: 12px;
    }
}

@media (max-width: 480px) {
    .thread-link {
        padding: 12px 16px;
        flex-direction: column;
        gap: 16px;
        align-items: stretch;
    }

    .thread-content {
        flex-direction: column;
        text-align: center;
        gap: 12px;
    }

    .thread-info {
        text-align: center;
    }

    .thread-title {
        font-size: 15px;
    }

    .thread-date {
        align-self: center;
        min-width: 120px;
    }

    .thread-arrow {
        align-self: center;
        margin: 0;
    }
}
</style>