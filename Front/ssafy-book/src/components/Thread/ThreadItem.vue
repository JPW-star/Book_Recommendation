<template>
    <div class="thread-card">
        <RouterLink :to="{ name: 'threadDetail', params: { threadId: props.thread.id, bookId: props.thread.book.id } }">
            <div class="thread-cover">
                <div class="thread-img">
                    <img :src="props.thread.book.cover" alt="도서 이미지">
                </div>
                <span>{{ props.thread.book.category.name }}</span>
            </div>

            <div class="thread-info">
                <h2>{{ props.thread.title }}</h2>
                <p>{{ props.thread.content }}</p>
                <div class="user-info">
                    <p class="username">{{ props.thread.user.username }}</p>
                    <p class="username">{{ createdAt }}</p>
                </div>
            </div>

        </RouterLink>
    </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
    thread: Object
})

const createdAt = computed(() => {
    return props.thread.created_at.slice(0, 10)
})
</script>

<style scoped>
.thread-card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    transition: all 0.3s ease;
    cursor: pointer;
}

.thread-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.thread-card a {
    text-decoration: none;
    color: inherit;
    display: block;
}

.thread-cover {
    position: relative;
    width: 100%;
    height: 200px;
    overflow: hidden;
    background: #f3f4f6;
}

.thread-img {
    width: 100%;
    height: 100%;
}

.thread-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
}

.thread-card:hover .thread-img img {
    transform: scale(1.05);
}

.thread-cover span {
    position: absolute;
    top: 12px;
    left: 12px;
    background: white;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 500;
    color: #374151;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.thread-info {
    padding: 20px;
}

.thread-info h2 {
    font-size: 1.1rem;
    font-weight: 600;
    color: #1a1a1a;
    margin: 0 0 12px 0;
    line-height: 1.4;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
}

.thread-info p {
    font-size: 0.9rem;
    color: #6b7280;
    line-height: 1.6;
    margin: 0 0 16px 0;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
}

.user-info {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 12px;
    border-top: 1px solid #e5e7eb;
}

.user-info .username {
    font-size: 0.85rem;
    color: #9ca3af;
    margin: 0;
    font-weight: 500;
}

.user-info .username:first-child {
    color: #374151;
    font-weight: 600;
}
</style>