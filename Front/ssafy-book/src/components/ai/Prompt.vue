<template>
    <div class="prompt-form">
        <h2>AI 도서 추천 설정</h2>

        <form @submit.prevent="submitForm">
            <!-- Genre Selection -->
            <div class="form-group">
                <label class="form-label">장르 선택</label>
                <select v-model="formData.genre" class="form-select">
                    <option value="">장르를 선택하세요</option>
                    <option value="소설">소설</option>
                    <option value="시/에세이">시/에세이</option>
                    <option value="경제/경영">경제/경영</option>
                    <option value="자기계발">자기계발</option>
                    <option value="인문/사회/역사">인문/사회/역사</option>
                    <option value="과학/IT">과학/IT</option>
                    <option value="어린이/청소년">어린이/청소년</option>
                    <option value="만화/웹툰">만화/웹툰</option>
                    <option value="수험서/자격증">수험서/자격증</option>
                    <option value="기타">기타</option>
                </select>
            </div>
            <!-- Mood Selection -->
            <div class="form-group">
                <label class="form-label">분위기</label>
                <TransitionGroup name="mood-list" tag="div" class="mood-grid">
                    <button v-for="mood in displayedMoods" :key="mood" type="button"
                        :class="['mood-btn', { active: formData.mood === mood }]" @click="formData.mood = mood">
                        {{ mood }}
                    </button>
                </TransitionGroup>
                <button type="button" :class="['show-more-btn', { active: showAllMoods }]" @click="toggleShowAllMoods">
                    <Transition name="text-fade" mode="out-in">
                        <span :key="showAllMoods ? 'hide' : 'show'">
                            {{ showAllMoods ? '간단히 보기' : '더 보기' }}
                        </span>
                    </Transition>
                    <span class="arrow">▼</span>
                </button>
            </div>
            <!-- Difficulty Selection -->
            <div class="form-group">
                <label class="form-label">독서 난이도</label>
                <div class="difficulty-options">
                    <label v-for="(diff, index) in difficulties" :key="diff"
                        :class="['difficulty-option', { selected: formData.difficulty === diff }]">
                        <input type="radio" v-model="formData.difficulty" :value="diff" class="difficulty-radio" />
                        <span class="difficulty-label">{{ diff }}</span>
                        <span class="difficulty-level">{{ index + 1 }}</span>
                    </label>
                </div>
            </div>
            <!-- Extra Request (Optional) -->
            <div class="form-group">
                <label class="form-label">
                    추가 요청사항
                    <span class="optional">(선택사항)</span>
                </label>
                <textarea v-model.trim="formData.extra_request" class="form-textarea"
                    placeholder="특별히 원하시는 내용이 있다면 입력해주세요..." rows="4"></textarea>
            </div>
            <!-- Submit Button -->
            <div class="form-actions">
                <input type="reset" value="초기화" class="btn btn-reset" @click.prevent="resetForm">
                <input type="submit" value="추천 받기" class="btn btn-submit">
            </div>
        </form>
    </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue';
import { useAIstore } from '@/stores/ai';
import { onBeforeRouteLeave } from 'vue-router';

const AIstore = useAIstore();

const showAllMoods = ref(false);

const moods = [
    "잔잔한",
    "따뜻한",
    "힐링되는",
    "유쾌한",

    "우울한",
    "현실적인",
    "고독한",
    "비극적인",

    "강렬한",
    "긴장감 있는",
    "몰입되는",
    "어두운",

    "몽환적인",
    "철학적인",
    "사색적인",
    "로맨틱한"
];

const displayedMoods = computed(() => {
    return showAllMoods.value ? moods : moods.slice(0, 4);
});

const toggleShowAllMoods = () => {
    showAllMoods.value = !showAllMoods.value;
};

const difficulties = [
    "가볍게 읽기",
    "편하게 읽기",
    "일반 독서",
    "집중 독서",
    "도전 독서"
];

const formData = reactive({
    genre: '',
    mood: '',
    difficulty: '',
    extra_request: ''
});

const submitForm = () => {
    if (!formData.genre) {
        alert('장르를 선택해주세요.');
        return;
    }
    if (!formData.mood) {
        alert('분위기를 선택해주세요.');
        return;
    }
    if (!formData.difficulty) {
        alert('독서 난이도를 선택해주세요.');
        return;
    }

    AIstore.submitAIRequest({ ...formData });
    
    // 페이지 맨 위로 스크롤
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
};

const resetForm = () => {
    formData.genre = '';
    formData.mood = '';
    formData.difficulty = '';
    formData.extra_request = '';
    AIstore.resetResults();
};

onBeforeRouteLeave(() => {
    if (formData.genre || formData.mood || formData.difficulty || formData.extra_request) {
        const leave = window.confirm('작성 중인 정보가 있습니다. 정말 나가시겠습니까?')
        if (!leave) {
            return false
        }
    }
})

</script>

<style scoped>
.prompt-form {
    max-width: 700px;
    margin: 0 auto;
    padding: 30px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

h2 {
    margin: 0 0 30px 0;
    color: #2c3e50;
    font-size: 1.8rem;
    text-align: center;
}

.form-group {
    margin-bottom: 30px;
}

.form-label {
    display: block;
    margin-bottom: 12px;
    color: #2c3e50;
    font-weight: 600;
    font-size: 1.1rem;
}

.optional {
    color: #95a5a6;
    font-size: 0.9rem;
    font-weight: normal;
}

.form-select {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 1rem;
    transition: all 0.3s;
    background: white;
    cursor: pointer;
}

.form-select:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.mood-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
}

.mood-btn {
    padding: 12px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    background: white;
    color: #555;
    font-size: 0.95rem;
    cursor: pointer;
    transition: all 0.3s;
}

.mood-btn:hover {
    border-color: #3498db;
    background: #f8f9fa;
}

.mood-btn.active {
    border-color: #3498db;
    background: #3498db;
    color: white;
    font-weight: 600;
}

.show-more-btn {
    width: 100%;
    margin-top: 12px;
    padding: 10px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    background: white;
    color: #555;
    font-size: 0.95rem;
    cursor: pointer;
    transition: all 0.3s;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
}

.show-more-btn:hover {
    border-color: #3498db;
    background: #f8f9fa;
    color: #3498db;
}

.show-more-btn .arrow {
    font-size: 0.8rem;
    transition: transform 0.3s;
}

.show-more-btn.active .arrow {
    transform: rotate(180deg);
}

.mood-list-enter-active,
.mood-list-leave-active {
    transition: all 0.3s ease;
}

.mood-list-enter-from {
    opacity: 0;
    transform: scale(0.8) translateY(-10px);
}

.mood-list-leave-to {
    opacity: 0;
    transform: scale(0.8) translateY(-10px);
}

.mood-list-move {
    transition: transform 0.4s ease;
}

.difficulty-options {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.difficulty-option {
    position: relative;
    display: flex;
    align-items: center;
    padding: 16px 20px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    background: white;
}

.difficulty-option:hover {
    border-color: #3498db;
    background: #f8f9fa;
}

.difficulty-option.selected {
    border-color: #3498db;
    background: #e8f4fd;
}

.difficulty-radio {
    margin-right: 12px;
    cursor: pointer;
}

.difficulty-label {
    flex: 1;
    font-size: 1rem;
    color: #2c3e50;
}

.difficulty-option.selected .difficulty-label {
    font-weight: 600;
    color: #3498db;
}

.difficulty-level {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    background: #ecf0f1;
    color: #7f8c8d;
    border-radius: 50%;
    font-weight: bold;
    font-size: 0.9rem;
}

.difficulty-option.selected .difficulty-level {
    background: #3498db;
    color: white;
}

.form-textarea {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 1rem;
    font-family: inherit;
    resize: vertical;
    transition: all 0.3s;
}

.form-textarea:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.form-textarea::placeholder {
    color: #bdc3c7;
}

.form-actions {
    display: flex;
    gap: 12px;
    margin-top: 30px;
}

.btn {
    flex: 1;
    padding: 14px 24px;
    border: none;
    border-radius: 8px;
    font-size: 1.1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s;
}

.btn-reset {
    background: #ecf0f1;
    color: #7f8c8d;
}

.btn-reset:hover {
    background: #bdc3c7;
    color: white;
}

.btn-submit {
    background: #3498db;
    color: white;
}

.btn-submit:hover {
    background: #2980b9;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
}

@media (max-width: 768px) {
    .prompt-form {
        padding: 20px;
    }

    .mood-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .form-actions {
        flex-direction: column;
    }
}
</style>