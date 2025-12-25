<template>
    <div class="book-card">
        <RouterLink :to="{ name: 'bookDetail', params: { id: book.id } }">
            <div class="book-img">
                <img :src="book.cover" :alt="book.title" />
            </div>

            <div class="book-info">
                <h3 class="book-title">{{ book.title }}</h3>
                <p class="book-author">{{ book.author }}</p>
                <p class="book-meta">
                    <span class="book-publisher">{{ book.publisher }}</span>
                    <span class="book-divider">|</span>
                    <span class="book-date">{{ book.pubdate }}</span>
                </p>
            </div>
        </RouterLink>
    </div>

</template>

<script setup>
import { useUserStore } from '@/stores/user';

const userStore = useUserStore()

defineProps({
    book: Object,
})

const likeBooks = function (book) {
    userStore.likeBooks(book)
}
</script>

<style scoped>
.book-card {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 8px 24px rgba(47, 79, 58, 0.08);
    transition: all 0.4s cubic-bezier(0.23, 1, 0.320, 1);
    border: 1px solid rgba(220, 232, 223, 0.5);
    backdrop-filter: blur(10px);
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.book-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 16px 32px rgba(47, 79, 58, 0.12);
    background: rgba(255, 255, 255, 1);
}

.book-card a {
    text-decoration: none;
    display: block;
    flex: 1;
}

.book-img {
    width: 100%;
    height: 360px;
    margin-bottom: 16px;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
}

.book-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.4s ease;
}

.book-card:hover .book-img img {
    transform: scale(1.03);
}

.book-info {
    text-align: center;
    flex: 1;
    display: flex;
    flex-direction: column;
}

.book-title {
    font-size: 16px;
    font-weight: 600;
    color: #1a2c21;
    margin: 0 0 8px;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    line-height: 1.4;
    min-height: 2.8em;
    word-break: keep-all;
}

.book-author {
    font-size: 14px;
    color: #3d6a4b;
    margin: 0 0 8px;
    opacity: 0.9;
    font-weight: 500;
}

.book-meta {
    margin: 0 0 16px;
    font-size: 12px;
    color: #6a9d78;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 6px;
}

.book-divider {
    color: rgba(220, 232, 223, 0.8);
    font-weight: 600;
}

form {
    margin-top: auto;
}

input[type="submit"] {
    width: 100%;
    padding: 10px 20px;
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    color: white;
    border: none;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

input[type="submit"]:hover {
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(74, 124, 90, 0.25);
}

input[type="submit"]:active {
    transform: translateY(0);
    box-shadow: 0 4px 12px rgba(74, 124, 90, 0.2);
}

@media (max-width: 768px) {
    .book-card {
        padding: 16px;
    }
    
    .book-img {
        height: 220px;
        margin-bottom: 12px;
    }
    
    .book-title {
        font-size: 15px;
    }
    
    .book-author {
        font-size: 13px;
    }
    
    .book-meta {
        font-size: 11px;
        margin-bottom: 12px;
    }
    
    input[type="submit"] {
        padding: 8px 16px;
        font-size: 12px;
    }
}
</style>