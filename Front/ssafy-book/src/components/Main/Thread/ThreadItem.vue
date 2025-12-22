<template>
    <RouterLink :to="{ name: 'threadDetail', params: { bookId: props.thread.book.id, threadId: props.thread.id } }"
        class="thread-link">
        <div class="thread-card">
            <div class="book-cover">
                <img :src="thread.book.cover" :alt="thread.book.title">
                <span class="chip">{{ categoryLabel }}</span>
            </div>

            <div class="text">
                <h3 class="thread-title">{{ props.thread.title }}</h3>
                <p class="desc">{{ truncatedContent }}</p>
                <div class="meta">
                    <span class="thread-user">{{ props.thread.user.username }}</span>
                    <span class="dot">•</span>
                    <span class="thread-date">{{ createdDate }}</span>
                </div>
            </div>
        </div>
    </RouterLink>
</template>

<script setup>
import { defineProps, computed } from 'vue'

const props = defineProps({
    thread: Object,
})

const createdDate = computed(() => {
    return props.thread.created_at.slice(0, 10)
})

const truncatedContent = computed(() => {
    const txt = props.thread?.content || ''
    const max = 110
    return txt.length > max ? txt.slice(0, max) + '...' : txt
})

const categoryLabel = computed(() => {
    const b = props.thread?.book || {}
    return b.category.name
})
</script>

<style scoped>
.thread-link {
    text-decoration: none;
    display: block;
}

.thread-card {
    background: #fff;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
    transition: transform 240ms ease, box-shadow 240ms ease;
    height: 100%;
    display: flex;
    flex-direction: column;
}

.thread-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.15);
}

.book-cover {
    position: relative;
    width: 100%;
    height: 240px;
    overflow: hidden;
}

.book-cover::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(0, 0, 0, 0) 0%, rgba(0, 0, 0, 0.15) 100%);
    z-index: 2;
}

.book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.chip {
    position: absolute;
    left: 16px;
    top: 16px;
    padding: 7px 14px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(8px);
    color: #2f4f3a;
    font-size: 12px;
    font-weight: 700;
    border-radius: 999px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    z-index: 3;
}

.text {
    padding: 20px;
    flex: 1;
    display: flex;
    flex-direction: column;
    text-align: center;
}

.thread-title {
    font-size: 19px;
    font-weight: 700;
    color: #1f2937;
    margin: 0 0 10px;
    line-height: 1.4;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
}

.desc {
    font-size: 14px;
    color: #6b7280;
    line-height: 1.6;
    margin: 0 0 auto;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.meta {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    font-size: 13px;
    color: #9ca3af;
    margin-top: 14px;
}

.thread-user {
    font-weight: 600;
    color: #4b5563;
}

.dot {
    color: #d1d5db;
}

.thread-date {
    color: #9ca3af;
}
</style>