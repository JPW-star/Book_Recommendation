<template>
    <div class="thread-detail-container">
        <div class="content-wrapper">
            <aside class="sidebar">
                <div class="sidebar-card">
                    <Profile :thread="thread" />
                </div>
                <div class="sidebar-card">
                    <Book :book="book" />
                </div>
            </aside>
            
            <main class="main-content">
                <article class="thread-article">
                    <Thread :thread="thread" />
                </article>
                
                <section class="comment-section">
                    <Comment :thread="thread" :book="book" />
                </section>
            </main>
        </div>
    </div>
</template>

<script setup>
import Comment from '@/components/ThreadDetail/Comment/Comment.vue';
import Profile from '@/components/ThreadDetail/Profile.vue';
import Book from '@/components/ThreadDetail/Book.vue';
import Thread from '@/components/ThreadDetail/Thread.vue';

import { onMounted, computed } from 'vue';
import { useThreadStore } from '@/stores/thread';
import { useBookStore } from '@/stores/book';
import { useRoute } from 'vue-router';

const route = useRoute()
const threadStore = useThreadStore()
const bookStore = useBookStore()

onMounted(() => {
    bookStore.getBooks()
    threadStore.getThreads()
})

const book = computed(() => {
    return bookStore.books.find((book) => {
        return book.id === Number(route.params.bookId)
    })
})

const thread = computed(() => {
    return threadStore.threads.find((thread) => {
        return thread.id === Number(route.params.threadId)
    })
})

</script>

<style scoped>
.thread-detail-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    background-color: #fafafa;
    min-height: 100vh;
}

.content-wrapper {
    display: grid;
    grid-template-columns: 280px 1fr;
    gap: 2rem;
    align-items: start;
}

/* Sidebar Styles */
.sidebar {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}

.sidebar-card {
    background: white;
    border-radius: 8px;
    padding: 1.5rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    border: 1px solid #e0e0e0;
}

/* Main Content Styles */
.main-content {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
    min-width: 0;
}

.thread-article {
    background: white;
    border-radius: 8px;
    padding: 2rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    border-left: 4px solid #43a047;
}

.comment-section {
    background: white;
    border-radius: 8px;
    padding: 2rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

/* Responsive Design */
@media (max-width: 1024px) {
    .content-wrapper {
        grid-template-columns: 1fr;
    }

    .sidebar {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1rem;
    }
}

@media (max-width: 768px) {
    .thread-detail-container {
        padding: 1rem;
    }

    .sidebar {
        grid-template-columns: 1fr;
    }
}
</style>