<template>
    <div class="home-main-visual">
        <div class="container">
            <div class="text">
                <p class="description">
                    Find books and build your own reading garden.
                </p>

                <div class="search-section">
                    <form @submit.prevent="search">
                        <input type="text" placeholder="Search..." class="search-box" v-model.trim="searchText">
                        <button type="submit" class="submit-button" aria-label="Search"></button>
                    </form>
                    <RouterLink :to="{ name: 'ai' }" class="ai-btn">
                        <span class="icon">🤖</span>
                        <span class="full-text">AI에게 추천 받기</span>
                    </RouterLink>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import Bestseller from './Bestseller.vue';

const searchText = ref('')
const router = useRouter()


const search = function () {
    router.push({ name: 'search', query: { target: searchText.value } })
}
</script>

<style scoped>
.home-main-visual {
    background: #fdfcf8;
    padding-bottom: 60px;
}

.container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 60px 40px 40px;
    height: 100vh;
}

.container-wide {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
}

.left {
    max-width: 720px;
}

.description {
    font-size: 42px;
    font-weight: 800;
    color: #1b1b1b;
    margin: 0 0 32px;
    line-height: 1.3;
}

.search-section {
    display: flex;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
}

/* Search form */
form {
    position: relative;
    display: inline-flex;
    align-items: center;
}

.search-box {
    width: 420px;
    height: 52px;
    border-radius: 999px;
    padding: 0 56px 0 24px;
    border: 2px solid #2f4f3a;
    background: #fff;
    font-size: 15px;
    outline: none;
    transition: all 200ms ease;
}

.search-box:focus {
    box-shadow: 0 0 0 4px rgba(47, 79, 58, 0.12);
    border-color: #2f4f3a;
}

.search-box::placeholder {
    color: #aaa;
}

.submit-button {
    position: absolute;
    right: 8px;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    border: none;
    background: #2f4f3a;
    color: #fff;
    cursor: pointer;
    transition: transform 200ms ease;
}

.submit-button:hover {
    transform: scale(1.08);
}

.submit-button::after {
    content: "→";
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-size: 18px;
    color: #fff;
}

/* AI Button */
.ai-btn {
    display: inline-flex;
    align-items: center;
    gap: 0;
    padding: 14px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    border-radius: 999px;
    font-size: 15px;
    font-weight: 600;
    text-decoration: none;
    box-shadow: 0 10px 28px rgba(102, 126, 234, 0.4);
    transition: all 240ms ease;
    overflow: hidden;
    white-space: nowrap;
}

.ai-btn:hover {
    gap: 8px;
}

.ai-btn .icon {
    font-size: 20px;
    flex-shrink: 0;
}

.ai-btn .full-text {
    max-width: 0;
    opacity: 0;
    transition: all 240ms ease;
    overflow: hidden;
}

.ai-btn:hover .full-text {
    max-width: 200px;
    opacity: 1;
}

/* Bestseller Section */
.bestseller-section {
    margin-top: 48px;
    padding: 40px 0;
    background: #fff;
    border-radius: 24px 24px 0 0;
}

.section-title {
    font-size: 28px;
    font-weight: 700;
    color: #2a2a2a;
    margin: 0 0 24px;
}

.slider-wrapper {
    position: relative;
}

/* Responsive */
@media (max-width: 768px) {
    .description {
        font-size: 32px;
    }

    .search-box {
        width: 100%;
        max-width: 420px;
    }

    .search-section {
        flex-direction: column;
        align-items: stretch;
    }

    .ai-btn {
        justify-content: center;
    }
}
</style>