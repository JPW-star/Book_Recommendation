<template>
    <div class="category-page">
        <div class="container">
            <aside class="sidebar">
                <h2 class="sidebar-title">카테고리</h2>
                <CategoryList />
            </aside>

            <main class="books-area">
                <div class="books-header">
                    <h2>{{ categoryName }} 카테고리 · {{ filteredBooks.length }}권</h2>
                </div>
                <BookList :books="displayedBooks" />
                
                <!-- 무한 스크롤 로딩 영역 -->
                <div v-if="isLoading" class="loading-area">
                    <div class="loading-spinner">
                        <div class="spinner"></div>
                        <p>책을 불러오는 중...</p>
                    </div>
                </div>
                
                <!-- 마지막 데이터 표시 -->
                <div v-if="hasReachedEnd && displayedBooks.length > 0" class="end-message">
                    <p>모든 책을 로드했습니다.</p>
                </div>
                
                <!-- 무한 스크롤 트리거 -->
                <div ref="scrollTrigger" class="scroll-trigger"></div>
            </main>
        </div>
    </div>
</template>

<script setup>
import BookList from '@/components/Category/BookList.vue';
import CategoryList from '@/components/Category/CategoryList.vue';
import { useBookStore } from '@/stores/book';
import { onMounted, computed, ref, watch, nextTick, onBeforeUnmount } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute()
const bookStore = useBookStore()

// 무한 스크롤 상태
const displayedBooks = ref([])
const isLoading = ref(false)
const hasReachedEnd = ref(false)
const scrollTrigger = ref(null)
const currentPage = ref(0)
const observer = ref(null)
const BOOKS_PER_PAGE = 12

onMounted(async () => {
    // await bookStore.getBooks()
    await bookStore.getCategories()
    
    // 초기 데이터 로드
    loadMoreBooks()
    
    // Intersection Observer 설정
    nextTick(() => {
        if (scrollTrigger.value) {
            observer.value = new IntersectionObserver(
                (entries) => {
                    const [entry] = entries
                    if (entry.isIntersecting && !isLoading.value && !hasReachedEnd.value) {
                        loadMoreBooks()
                    }
                },
                {
                    root: null,
                    rootMargin: '100px',
                    threshold: 0.1
                }
            )
            observer.value.observe(scrollTrigger.value)
        }
    })
})

// 컬포넌트 언마운트 시 정리
onBeforeUnmount(() => {
    if (observer.value) {
        observer.value.disconnect()
    }
})


const filteredBooks = computed(() => {
    const targetCategory = Number(route.query.category)

    if (!targetCategory) {
        return bookStore.books
    }

    return bookStore.books.filter((book) => {
        return book.category === targetCategory
    })
})

const categoryName = computed(() => {
    const targetCategory = Number(route.query.category)
    const category = bookStore.categories.find(cat => cat.id === targetCategory)
    return category ? category.name : '전체'
})

// 더 많은 책 로드 함수
const loadMoreBooks = () => {
    if (isLoading.value || hasReachedEnd.value) return
    
    isLoading.value = true
    
    // 시뮬레이션: 비동기 로딩
    setTimeout(() => {
        const startIndex = currentPage.value * BOOKS_PER_PAGE
        const endIndex = startIndex + BOOKS_PER_PAGE
        const newBooks = filteredBooks.value.slice(startIndex, endIndex)
        
        if (newBooks.length > 0) {
            displayedBooks.value.push(...newBooks)
            currentPage.value++
        }
        
        // 더 이상 로드할 데이터가 없는지 확인
        if (endIndex >= filteredBooks.value.length) {
            hasReachedEnd.value = true
        }
        
        isLoading.value = false
    }, 300) // 0.3초 로딩 시뮬레이션
}

// 카테고리 변경 시 리셋
watch(() => route.query.category, () => {
    // 상태 초기화
    displayedBooks.value = []
    currentPage.value = 0
    hasReachedEnd.value = false
    
    // 새 데이터 로드
    nextTick(() => {
        loadMoreBooks()
    })
})



</script>

<style scoped>
.category-page {
    background: linear-gradient(135deg, #f4f7f5 0%, #e8f5eb 50%, #dce8df 100%);
    min-height: 100vh;
    padding: 112px 0 80px;
    /* 72px (header height) + 40px (original top padding) */
    position: relative;
}

.category-page::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 80%, rgba(106, 157, 120, 0.1) 0%, transparent 50%),
        radial-gradient(circle at 80% 20%, rgba(143, 184, 154, 0.1) 0%, transparent 50%);
    pointer-events: none;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    display: grid;
    grid-template-columns: 280px 1fr;
    gap: 40px;
    position: relative;
}

.sidebar {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 32px;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    position: sticky;
    top: 112px;
    /* 72px (header height) + 40px (spacing) */
    align-self: start;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.sidebar:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
}

.sidebar-title {
    margin: 0 0 24px;
    font-size: 20px;
    font-weight: 700;
    color: #2f4f3a;
    font-family: 'Playfair Display', serif;
    position: relative;
    padding-bottom: 12px;
}

.sidebar-title::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    width: 60px;
    height: 3px;
    background: linear-gradient(90deg, #4a7c5a 0%, #8fb89a 100%);
    border-radius: 2px;
}

.books-area {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 32px;
    box-shadow: 0 12px 40px rgba(74, 124, 90, 0.1);
    border: 1px solid rgba(220, 232, 223, 0.6);
    backdrop-filter: blur(10px);
    min-height: 400px;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.books-area:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 50px rgba(74, 124, 90, 0.15);
}

.books-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 32px;
    padding-bottom: 16px;
    border-bottom: 2px solid rgba(220, 232, 223, 0.5);
}

.books-header h2 {
    margin: 0;
    font-size: 24px;
    font-weight: 700;
    color: #1a2c21;
    font-family: 'Playfair Display', serif;
}

.books-count {
    margin: 0;
    font-size: 14px;
    color: #6a9d78;
    background: rgba(220, 232, 223, 0.4);
    padding: 4px 12px;
    border-radius: 16px;
    font-weight: 500;
}

/* 무한 스크롤 로딩 스타일 */
.loading-area {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 40px 0;
}

.loading-spinner {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
}

.spinner {
    width: 40px;
    height: 40px;
    border: 3px solid rgba(74, 124, 90, 0.2);
    border-top: 3px solid #4a7c5a;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.loading-spinner p {
    margin: 0;
    color: #6a9d78;
    font-size: 14px;
    font-weight: 500;
}

.end-message {
    text-align: center;
    padding: 40px;
    margin-top: 24px;
    background: rgba(220, 232, 223, 0.3);
    border-radius: 16px;
    border: 1px dashed rgba(106, 157, 120, 0.4);
}

.end-message p {
    margin: 0;
    color: #6a9d78;
    font-size: 15px;
    font-weight: 500;
}

.scroll-trigger {
    height: 20px;
    margin-top: 20px;
}

@media (max-width: 1024px) {
    .container {
        grid-template-columns: 1fr;
        gap: 24px;
    }

    .sidebar {
        position: static;
        padding: 24px;
    }

    .sidebar-title {
        font-size: 18px;
        margin-bottom: 20px;
    }

    .books-area {
        padding: 24px;
    }

    .books-header h2 {
        font-size: 22px;
    }
}

@media (max-width: 640px) {
    .category-page {
        padding: 92px 0 60px;
        /* 72px (header height) + 20px (reduced top padding for mobile) */
    }

    .container {
        padding: 0 20px;
        gap: 20px;
    }

    .books-area,
    .sidebar {
        padding: 20px;
        border-radius: 16px;
    }

    .sidebar-title {
        font-size: 18px;
    }

    .books-header {
        margin-bottom: 24px;
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
    }

    .books-header h2 {
        font-size: 20px;
    }
}
</style>