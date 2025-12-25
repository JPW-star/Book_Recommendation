<template>
    <div class="bestseller-wrapper">
        <div class="container">
            <h1>베스트셀러</h1>
            <p>독서 정원에서 가장 사랑받는 책들을 만나보세요</p>
            <div class="slider-container" v-if="bookStore.topBooks.length > 1">
                <button 
                    class="slider-arrow slider-arrow--prev" 
                    @click="prevSlide"
                    :disabled="currentIndex === 0"
                >
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="15,18 9,12 15,6"></polyline>
                    </svg>
                </button>
                
                <div class="slider-wrapper" ref="sliderWrapper">
                    <div class="slider-track" 
                         :style="{ transform: `translateX(-${currentIndex * slideWidth}px)` }">
                        <BestsellerItem v-for="book in bookStore.topBooks" :key="book.id" :book="book" />
                    </div>
                </div>
                
                <button 
                    class="slider-arrow slider-arrow--next" 
                    @click="nextSlide"
                    :disabled="currentIndex >= maxIndex"
                >
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="9,6 15,12 9,18"></polyline>
                    </svg>
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, computed, ref, onUnmounted, nextTick } from 'vue';
import { useBookStore } from '@/stores/book';
import { useUserStore } from '@/stores/user';
import BestsellerItem from '@/components/Main/BestsellerItem.vue';

const bookStore = useBookStore()
const currentIndex = ref(0)
const sliderWrapper = ref(null)
const slideWidth = ref(320) // 카드 크기 + 간격
const autoSlideInterval = ref(null)

onMounted(async () => {
    await bookStore.getTopBooks()
    await nextTick()
    calculateSlideWidth()
    startAutoSlide()
    window.addEventListener('resize', calculateSlideWidth)
})

onUnmounted(() => {
    stopAutoSlide()
    window.removeEventListener('resize', calculateSlideWidth)
})

const calculateSlideWidth = () => {
    if (sliderWrapper.value) {
        const containerWidth = sliderWrapper.value.offsetWidth
        const cardWidth = 300 // 카드 크기
        const gap = 24 // 간격
        slideWidth.value = cardWidth + gap
    }
}

const maxIndex = computed(() => {
    if (!bookStore.topBooks.length) return 0
    const visibleCards = Math.floor(sliderWrapper.value?.offsetWidth / slideWidth.value) || 3
    return Math.max(0, bookStore.topBooks.length - visibleCards)
})

const nextSlide = () => {
    if (currentIndex.value < maxIndex.value) {
        currentIndex.value++
    } else {
        currentIndex.value = 0 // 끝에서 처음으로
    }
}

const prevSlide = () => {
    if (currentIndex.value > 0) {
        currentIndex.value--
    } else {
        currentIndex.value = maxIndex.value // 처음에서 끝으로
    }
}

const startAutoSlide = () => {
    autoSlideInterval.value = setInterval(() => {
        nextSlide()
    }, 4000) // 4초마다 자동 슬라이드
}

const stopAutoSlide = () => {
    if (autoSlideInterval.value) {
        clearInterval(autoSlideInterval.value)
        autoSlideInterval.value = null
    }
}

const starRates = computed(() => {
    const fiveStarScore = firstBook?.value.customerReviewRank / 2
    const halfStarScore = Math.round(fiveStarScore * 2) / 2
    return `${(halfStarScore / 5) * 100}%`
})

</script>

<style scoped>
/* Wrapper */
.bestseller-wrapper {
    background: linear-gradient(135deg, #f0f5f1 0%, #f9f6ef 100%);
    padding: 80px 0;
    position: relative;
}

.bestseller-wrapper::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="20" cy="20" r="2" fill="%23dce8df" opacity="0.5"/><circle cx="80" cy="60" r="1.5" fill="%23b8d1be" opacity="0.4"/><circle cx="40" cy="80" r="1" fill="%236a9d78" opacity="0.3"/></svg>') repeat;
    pointer-events: none;
}

.bestseller-wrapper::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
        /* 배경 책들 */
        linear-gradient(45deg, transparent 30px, rgba(74, 124, 90, 0.1) 30px, rgba(74, 124, 90, 0.1) 35px, transparent 35px),
        linear-gradient(-45deg, transparent 25px, rgba(143, 184, 154, 0.08) 25px, rgba(143, 184, 154, 0.08) 30px, transparent 30px),
        linear-gradient(135deg, transparent 20px, rgba(106, 157, 120, 0.06) 20px, rgba(106, 157, 120, 0.06) 25px, transparent 25px),
        linear-gradient(-135deg, transparent 35px, rgba(184, 209, 190, 0.05) 35px, rgba(184, 209, 190, 0.05) 40px, transparent 40px);
    background-size: 150px 200px, 120px 180px, 180px 220px, 200px 160px;
    background-position: 5% 15%, 85% 25%, 25% 75%, 75% 85%;
    background-repeat: no-repeat;
    opacity: 0.3;
    pointer-events: none;
    z-index: 1;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    position: relative;
    z-index: 2;
}

/* 제목 섭션 */
h1 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a2c21;
    margin: 0 0 16px;
    text-align: center;
}

p {
    font-size: 1.1rem;
    color: #3d6a4b;
    text-align: center;
    margin: 0 0 48px;
    opacity: 0.9;
}

/* 슬라이더 컨테이너 */
.slider-container {
    position: relative;
    display: flex;
    align-items: center;
    gap: 20px;
}

.slider-wrapper {
    flex: 1;
    overflow: hidden;
    border-radius: 16px;
    padding: 24px;
}

.slider-track {
    display: flex;
    gap: 24px;
    transition: transform 0.6s cubic-bezier(0.23, 1, 0.320, 1);
}

/* 화살표 버튼 */
.slider-arrow {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: linear-gradient(135deg, #4a7c5a 0%, #3d6a4b 100%);
    border: none;
    color: white;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    box-shadow: 0 4px 20px rgba(47, 79, 58, 0.15);
    flex-shrink: 0;
}

.slider-arrow:not(:disabled):hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 8px 28px rgba(47, 79, 58, 0.25);
    background: linear-gradient(135deg, #5a8c6a 0%, #4d7a5b 100%);
}

.slider-arrow:disabled {
    opacity: 0.4;
    cursor: not-allowed;
    transform: none;
}

.slider-arrow svg {
    width: 24px;
    height: 24px;
    transition: transform 0.3s ease;
}

.slider-arrow:not(:disabled):hover svg {
    transform: scale(1.1);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
    .container {
        padding: 0 20px;
    }
    
    h1 {
        font-size: 2rem;
    }
    
    .slider-arrow {
        width: 48px;
        height: 48px;
    }
    
    .slider-arrow svg {
        width: 20px;
        height: 20px;
    }
    
    .slider-wrapper {
        padding: 16px;
    }
}
</style>