<template>
    <div class="search-result-container">
        <div class="content-wrapper">
            <!-- 헤더 섹션 -->
            <header class="search-header" v-if="target.length > 0">
                <div class="header-content">
                    <div class="search-icon-wrapper">
                        <span class="search-icon">🔍</span>
                    </div>
                    <div class="header-text">
                        <h1 class="search-title">"{{ target }}" search result</h1>
                        <div class="result-count">{{ filteredBooks.length }}개의 결과를 찾았습니다</div>
                    </div>
                </div>
                <div class="header-decoration"></div>
            </header>

            <!-- 검색 결과 섹션 -->
            <main class="results-section">
                <!-- 결과 없음 -->
                <div v-if="filteredBooks.length === 0" class="no-results">
                    <div class="no-results-icon">📚</div>
                    <p class="no-results-text">검색 결과가 없습니다.</p>
                    <div class="no-results-suggestion">다른 키워드로 검색해보세요</div>
                </div>

                <!-- 검색 결과 목록 -->
                <div v-else class="books-grid">
                    <RouterLink 
                        v-for="book in filteredBooks" 
                        :key="book.id" 
                        :to="{ name: 'bookDetail', params: { id: book.id } }"
                        class="book-card-link"
                    >
                        <article class="book-card">
                            <div class="book-image-wrapper">
                                <img :src="book.cover" :alt="book.title" class="book-image">
                                <div class="image-overlay"></div>
                            </div>
                            <div class="book-details">
                                <h3 class="book-title">{{ book.title }}</h3>
                                <p class="book-author">{{ book.author }}</p>
                            </div>
                        </article>
                    </RouterLink>
                </div>
            </main>
        </div>
    </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useBookStore } from '@/stores/book'

const route = useRoute()
const bookStore = useBookStore()

onMounted(() => {
    // bookStore.getBooks()
})

const target = computed(() => {
    return route.query.target || ""
})


const filteredBooks = computed(() => {
    if (!target.value) return []

    return bookStore.books.filter((book) => {
        return (
            book.title.includes(target.value) ||
            book.author.includes(target.value)
        )
    })
})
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

.search-result-container {
    min-height: 100vh;
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
    padding: 112px 0 80px;
    position: relative;
    word-break: keep-all;
}

.search-result-container::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 80%, rgba(106, 157, 120, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(143, 184, 154, 0.08) 0%, transparent 50%);
    pointer-events: none;
}

.content-wrapper {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
    position: relative;
    z-index: 1;
}

/* 헤더 섹션 */
.search-header {
    margin-bottom: 48px;
    text-align: center;
}

.header-content {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
    margin-bottom: 20px;
}

.search-icon-wrapper {
    width: 60px;
    height: 60px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.8) 0%, rgba(184, 209, 190, 0.8) 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid rgba(106, 157, 120, 0.3);
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 24px rgba(74, 124, 90, 0.15);
}

.search-icon {
    font-size: 24px;
    filter: drop-shadow(0 2px 4px rgba(74, 124, 90, 0.2));
}

.header-text {
    flex: 1;
    text-align: left;
}

.search-title {
    font-size: 36px;
    font-weight: 700;
    color: var(--garden-text);
    margin: 0 0 8px 0;
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.5px;
    text-shadow: 0 2px 4px rgba(26, 44, 33, 0.1);
}

.result-count {
    font-size: 16px;
    color: var(--garden-text-light);
    font-weight: 500;
    opacity: 0.8;
    margin-top: 12px;
}

.header-decoration {
    width: 120px;
    height: 3px;
    background: linear-gradient(90deg, 
        var(--garden-primary) 0%, 
        var(--garden-secondary) 50%, 
        var(--garden-light) 100%);
    border-radius: 2px;
    margin: 0 auto;
    box-shadow: 0 2px 8px rgba(74, 124, 90, 0.2);
}

/* 결과 없음 섹션 */
.no-results {
    text-align: center;
    padding: 80px 20px;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 24px;
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.08);
}

.no-results-icon {
    font-size: 64px;
    margin-bottom: 24px;
    filter: drop-shadow(0 4px 8px rgba(74, 124, 90, 0.2));
}

.no-results-text {
    font-size: 24px;
    font-weight: 600;
    color: var(--garden-text);
    margin: 0 0 12px 0;
    font-family: 'Playfair Display', serif;
}

.no-results-suggestion {
    font-size: 16px;
    color: var(--garden-text-light);
    opacity: 0.8;
}

/* 검색 결과 그리드 */
.books-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 32px;
    padding: 20px 0;
}

.book-card-link {
    text-decoration: none;
    color: inherit;
    display: block;
}

.book-card {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    border: 1px solid rgba(220, 232, 223, 0.6);
    padding: 24px;
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px rgba(74, 124, 90, 0.08);
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    cursor: pointer;
    position: relative;
    overflow: hidden;
}

.book-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 30% 30%, rgba(220, 232, 223, 0.2) 0%, transparent 60%);
    pointer-events: none;
}

.book-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 16px 48px rgba(74, 124, 90, 0.15);
    border-color: rgba(106, 157, 120, 0.4);
}

.book-image-wrapper {
    position: relative;
    width: 100%;
    max-width: 160px;
    aspect-ratio: 3/4;
    margin: 0 auto 20px;
    overflow: hidden;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(74, 124, 90, 0.2);
}

.book-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: all 0.3s ease;
}

.image-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(135deg, transparent 0%, rgba(106, 157, 120, 0.1) 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.book-card:hover .book-image {
    transform: scale(1.05);
}

.book-card:hover .image-overlay {
    opacity: 1;
}

.book-details {
    text-align: center;
    position: relative;
    z-index: 1;
}

.book-title {
    font-size: 18px;
    font-weight: 700;
    color: var(--garden-text);
    margin: 0 0 8px 0;
    line-height: 1.4;
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.3px;
    word-break: keep-all;
}

.book-author {
    font-size: 15px;
    color: var(--garden-text-light);
    margin: 0 0 16px 0;
    font-weight: 500;
    opacity: 0.9;
}

.book-meta {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.6) 0%, rgba(184, 209, 190, 0.6) 100%);
    border-radius: 16px;
    border: 1px solid rgba(106, 157, 120, 0.3);
    backdrop-filter: blur(5px);
}

.meta-icon {
    font-size: 12px;
}

.meta-text {
    font-size: 12px;
    font-weight: 600;
    color: var(--garden-primary);
    letter-spacing: 0.5px;
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .search-result-container {
        padding: 88px 0 60px;
    }
    
    .content-wrapper {
        padding: 0 16px;
    }
    
    .search-header {
        margin-bottom: 36px;
    }
    
    .header-content {
        flex-direction: column;
        gap: 16px;
        text-align: center;
    }
    
    .header-text {
        text-align: center;
    }
    
    .search-icon-wrapper {
        width: 50px;
        height: 50px;
    }
    
    .search-icon {
        font-size: 20px;
    }
    
    .search-title {
        font-size: 28px;
    }
    
    .result-count {
        font-size: 14px;
    }
    
    .books-grid {
        grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
        gap: 24px;
    }
    
    .book-card {
        padding: 20px;
    }
    
    .book-image-wrapper {
        max-width: 140px;
        margin-bottom: 16px;
    }
    
    .book-title {
        font-size: 16px;
    }
    
    .book-author {
        font-size: 14px;
        margin-bottom: 12px;
    }
    
    .no-results {
        padding: 60px 20px;
    }
    
    .no-results-icon {
        font-size: 48px;
        margin-bottom: 20px;
    }
    
    .no-results-text {
        font-size: 20px;
    }
}

@media (max-width: 480px) {
    .search-result-container {
        padding: 80px 0 40px;
    }
    
    .content-wrapper {
        padding: 0 12px;
    }
    
    .search-title {
        font-size: 24px;
        line-height: 1.3;
    }
    
    .books-grid {
        grid-template-columns: 1fr;
        gap: 20px;
    }
    
    .book-card {
        padding: 16px;
    }
    
    .book-image-wrapper {
        max-width: 120px;
        margin-bottom: 14px;
    }
    
    .book-title {
        font-size: 15px;
    }
    
    .book-author {
        font-size: 13px;
    }
    
    .no-results {
        padding: 40px 16px;
    }
    
    .no-results-text {
        font-size: 18px;
    }
    
    .no-results-suggestion {
        font-size: 14px;
    }
}
</style>