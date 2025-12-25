<template>
    <div class="categories-wrapper">
        <div class="container">
            <div class="header">
                <h2>카테고리</h2>
                <p>관심 분야의 책을 만나보세요</p>
            </div>
            <ul class="category-grid" v-if="bookStore.categories">
                <li v-for="(category, index) in bookStore.categories" :key="category.id" 
                    @click="goToCategoryPage(category.id)"
                    :class="`category-card category-card--${index + 1}`">
                    <div class="icon-wrapper">
                        <svg class="category-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <!-- 소설/문학 -->
                            <path v-if="index === 0" d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                            <path v-if="index === 0" d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                            
                            <!-- 자기계발/에세이 -->
                            <path v-if="index === 1" d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10 10-4.5 10-10S17.5 2 12 2z"/>
                            <path v-if="index === 1" d="M12 6v6l4 2"/>
                            <circle v-if="index === 1" cx="12" cy="12" r="1"/>
                            
                            <!-- 비즈니스/경제 -->
                            <path v-if="index === 2" d="M3 3v18h18"/>
                            <path v-if="index === 2" d="M7 12l4-4 4 4 6-6"/>
                            
                            <!-- 과학/기술 -->
                            <circle v-if="index === 3" cx="12" cy="12" r="3"/>
                            <path v-if="index === 3" d="M12 1v6m0 6v6m11-7h-6m-6 0H1"/>
                            
                            <!-- 역사/철학 -->
                            <path v-if="index === 4" d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                            <polyline v-if="index === 4" points="14,2 14,8 20,8"/>
                            <line v-if="index === 4" x1="16" y1="13" x2="8" y2="13"/>
                            <line v-if="index === 4" x1="16" y1="17" x2="8" y2="17"/>
                            <polyline v-if="index === 4" points="10,9 9,9 8,9"/>
                            
                            <!-- 아동/청소년 -->
                            <circle v-if="index === 5" cx="12" cy="8" r="5"/>
                            <path v-if="index === 5" d="M20 21a8 8 0 1 0-16 0"/>
                            <path v-if="index === 5" d="M12 14v7"/>
                            
                            <!-- 예술/디자인 -->
                            <rect v-if="index === 6" x="2" y="3" width="20" height="14" rx="2" ry="2"/>
                            <line v-if="index === 6" x1="8" y1="21" x2="16" y2="21"/>
                            <line v-if="index === 6" x1="12" y1="17" x2="12" y2="21"/>
                            
                            <!-- 인문/사회 -->
                            <path v-if="index === 7" d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                            <circle v-if="index === 7" cx="9" cy="7" r="4"/>
                            <path v-if="index === 7" d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                            <path v-if="index === 7" d="M16 3.13a4 4 0 0 1 0 7.75"/>
                            
                            <!-- 어학/외국어 -->
                            <circle v-if="index === 8" cx="12" cy="12" r="10"/>
                            <path v-if="index === 8" d="M2 12h20"/>
                            <path v-if="index === 8" d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                            
                            <!-- 여행/취미 -->
                            <path v-if="index === 9" d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
                            <circle v-if="index === 9" cx="12" cy="10" r="3"/>
                            
                            <!-- 기본 아이콘 (추가 카테고리들에 대비) -->
                            <path v-if="index > 9" d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                            <path v-if="index > 9" d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                        </svg>
                    </div>
                    <h3>{{ category.name }}</h3>
                </li>
            </ul>
        </div>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import { useRouter, RouterLink } from 'vue-router';

const bookStore = useBookStore()
const router = useRouter()

onMounted(() => {
    // bookStore.getCategories()
})

const goToCategoryPage = function (categoryId) {
    router.push({
        name: 'category',
        query: { category: categoryId }
    })
}
</script>

<style scoped>
.categories-wrapper {
    padding: 80px 0;
    background: linear-gradient(135deg, #fdfcf8 0%, #f9f6ef 100%);
    position: relative;
}

.categories-wrapper::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="25" cy="25" r="1.5" fill="%23dce8df" opacity="0.6"/><circle cx="75" cy="75" r="1" fill="%23b8d1be" opacity="0.4"/><circle cx="50" cy="10" r="1.2" fill="%236a9d78" opacity="0.3"/><circle cx="10" cy="60" r="0.8" fill="%238fb89a" opacity="0.5"/></svg>') repeat;
    pointer-events: none;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    position: relative;
    z-index: 2;
}

.header {
    text-align: center;
    margin-bottom: 48px;
}

.header h2 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 12px 0;
}

.header p {
    font-size: 1.1rem;
    color: #3d6a4b;
    margin: 0;
    opacity: 0.9;
}

.view-all {
    font-size: 15px;
    color: #3d6a4b;
    text-decoration: none;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    padding: 12px 24px;
    border-radius: 24px;
    background: rgba(255, 255, 255, 0.7);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(220, 232, 223, 0.5);
    font-weight: 500;
}

.view-all:hover {
    color: #1a2c21;
    background: rgba(255, 255, 255, 0.95);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.1);
}

.category-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 24px;
    list-style: none;
    padding: 0;
    margin: 0;
}

.category-card {
    background: rgba(255, 255, 255, 0.8);
    border-radius: 20px;
    padding: 40px 32px;
    text-align: center;
    cursor: pointer;
    transition: all 0.4s cubic-bezier(0.23, 1, 0.320, 1);
    border: 1px solid rgba(220, 232, 223, 0.3);
    backdrop-filter: blur(10px);
    position: relative;
    overflow: hidden;
}

.category-card--1 {
    background: linear-gradient(135deg, rgba(240, 245, 241, 0.9) 0%, rgba(220, 232, 223, 0.8) 100%);
}

.category-card--2 {
    background: linear-gradient(135deg, rgba(249, 246, 239, 0.9) 0%, rgba(232, 220, 198, 0.8) 100%);
}

.category-card--3 {
    background: linear-gradient(135deg, rgba(184, 209, 190, 0.3) 0%, rgba(143, 184, 154, 0.2) 100%);
}

.category-card--4 {
    background: linear-gradient(135deg, rgba(106, 157, 120, 0.2) 0%, rgba(74, 124, 90, 0.15) 100%);
}

.category-card--5 {
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.6) 0%, rgba(184, 209, 190, 0.4) 100%);
}

.category-card--6 {
    background: linear-gradient(135deg, rgba(106, 157, 120, 0.25) 0%, rgba(143, 184, 154, 0.2) 100%);
}

.category-card--7 {
    background: linear-gradient(135deg, rgba(212, 196, 168, 0.3) 0%, rgba(191, 168, 130, 0.2) 100%);
}

.category-card--8 {
    background: linear-gradient(135deg, rgba(143, 184, 154, 0.2) 0%, rgba(74, 124, 90, 0.15) 100%);
}

.category-card--9 {
    background: linear-gradient(135deg, rgba(184, 209, 190, 0.4) 0%, rgba(106, 157, 120, 0.25) 100%);
}

.category-card--10,
.category-card:nth-child(n+11) {
    background: linear-gradient(135deg, rgba(220, 232, 223, 0.5) 0%, rgba(184, 209, 190, 0.3) 100%);
}

.category-card:hover {
    transform: translateY(-12px);
    box-shadow: 0 20px 40px rgba(47, 79, 58, 0.15);
    background: rgba(255, 255, 255, 0.95);
}

.icon-wrapper {
    width: 80px;
    height: 80px;
    margin: 0 auto 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.9);
    border-radius: 50%;
    box-shadow: 0 4px 16px rgba(47, 79, 58, 0.1);
    transition: all 0.3s ease;
}

.category-card:hover .icon-wrapper {
    background: rgba(255, 255, 255, 1);
    transform: scale(1.1);
    box-shadow: 0 6px 24px rgba(47, 79, 58, 0.15);
}

.category-icon {
    width: 32px;
    height: 32px;
    color: #3d6a4b;
    transition: all 0.3s ease;
}

.category-card:hover .category-icon {
    color: #1a2c21;
    transform: scale(1.1);
}

.category-card h3 {
    font-size: 18px;
    font-weight: 600;
    color: #1a2c21;
    margin: 0;
    word-break: keep-all;
    line-height: 1.4;
}

@media (max-width: 1024px) {
    .category-grid {
        grid-template-columns: repeat(3, 1fr);
        gap: 20px;
    }
}

@media (max-width: 768px) {
    .categories-wrapper {
        padding: 60px 0;
    }
    
    .container {
        padding: 0 20px;
    }
    
    .category-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 20px;
    }

    .category-card {
        padding: 32px 24px;
    }

    .header h2 {
        font-size: 2rem;
    }
    
    .icon-wrapper {
        width: 70px;
        height: 70px;
    }
    
    .category-icon {
        width: 28px;
        height: 28px;
    }
}
</style>