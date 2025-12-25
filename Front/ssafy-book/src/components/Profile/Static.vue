<template>
    <div class="static-container">
        <!-- Left: Calendar Card -->
        <div class="calendar-section card-base">
            <div class="calendar-header">
                <button @click="prevMonth" class="nav-btn" aria-label="Previous month">◀</button>
                <h2>{{ currentYear }}년 {{ currentMonth + 1 }}월</h2>
                <button @click="nextMonth" class="nav-btn" aria-label="Next month">▶</button>
            </div>

            <div class="calendar-content">
                <div class="calendar-grid">
                    <div class="weekday" v-for="day in weekdays" :key="day">{{ day }}</div>
                    <div v-for="date in calendarDates" :key="date.key" :class="['date-cell', {
                        'empty': date.isEmpty,
                        'today': date.isToday,
                        'has-thread': date.threadCount > 0,
                        'selected': date.isSelected
                    }]" @click="selectDate(date)">
                        <span class="date-number" v-if="!date.isEmpty">{{ date.day }}</span>
                        <span v-if="date.threadCount > 0" class="thread-badge">{{ date.threadCount }}</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Right: Thread Card -->
        <div class="thread-section card-base">
            <Thread :selectedDate="selectedDate" />
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useThreadStore } from '@/stores/thread';
import Thread from './Thread.vue';

const threadStore = useThreadStore();

const currentYear = ref(new Date().getFullYear());
const currentMonth = ref(new Date().getMonth());
const selectedDate = ref(null);
const weekdays = ['일', '월', '화', '수', '목', '금', '토'];

onMounted(() => {
    threadStore.getMyThreads();
});

const prevMonth = () => {
    if (currentMonth.value === 0) {
        currentMonth.value = 11;
        currentYear.value--;
    } else {
        currentMonth.value--;
    }
};

const nextMonth = () => {
    if (currentMonth.value === 11) {
        currentMonth.value = 0;
        currentYear.value++;
    } else {
        currentMonth.value++;
    }
};

const calendarDates = computed(() => {
    const firstDay = new Date(currentYear.value, currentMonth.value, 1);
    const lastDay = new Date(currentYear.value, currentMonth.value + 1, 0);
    const today = new Date();

    const dates = [];
    for (let i = 0; i < firstDay.getDay(); i++) {
        dates.push({ isEmpty: true, key: `empty-${i}` });
    }

    for (let day = 1; day <= lastDay.getDate(); day++) {
        const dateStr = `${currentYear.value}-${String(currentMonth.value + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const threadCount = threadStore.myThreads.filter(thread =>
            thread.created_at && thread.created_at.startsWith(dateStr)
        ).length;

        dates.push({
            day,
            dateStr,
            threadCount,
            isToday: today.getFullYear() === currentYear.value && today.getMonth() === currentMonth.value && today.getDate() === day,
            isSelected: selectedDate.value === dateStr,
            isEmpty: false,
            key: `date-${day}`
        });
    }

    return dates;
});

const selectDate = (date) => {
    if (date.isEmpty) return;
    selectedDate.value = date.dateStr;
};
</script>

<style scoped>
.static-container {
    width: 100%;
    display: grid;
    grid-template-columns: 550px 1fr;
    grid-template-rows: 580px;
    /* Consistently fixed height */
    gap: 30px;
    align-items: stretch;
}

.card-base {
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 20px 60px rgba(47, 79, 58, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.8);
    box-sizing: border-box;
    min-width: 0;
    overflow: hidden;
}

.calendar-section {
    display: flex;
    flex-direction: column;
}

.calendar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
    flex-shrink: 0;
}

.calendar-header h2 {
    margin: 0;
    color: #1a2c21;
    font-size: 1.25rem;
    font-weight: 700;
}

.nav-btn {
    background: #f0f5f1;
    color: #2f4f3a;
    border: none;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    cursor: pointer;
    font-size: 0.8rem;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.nav-btn:hover {
    background: #dce8df;
    transform: scale(1.1);
}

.calendar-content {
    flex: 1;
    display: flex;
    align-items: center;
}

.calendar-grid {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
}

.weekday {
    text-align: center;
    padding: 10px 0;
    font-weight: 700;
    font-size: 0.75rem;
    color: #4a7c5a;
    text-transform: uppercase;
}

.date-cell {
    position: relative;
    aspect-ratio: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
    background: white;
    border: 1.5px solid #f0f5f1;
}

.date-cell.empty {
    background: transparent;
    border: none;
    cursor: default;
}

.date-cell:not(.empty):hover {
    border-color: #6a9d78;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.1);
}

.date-cell.today {
    background: #f0f5f1;
    border-color: #6a9d78;
    color: #1a2c21;
    font-weight: 700;
}

.date-cell.has-thread {
    background: #fcfdfc;
}

.date-cell.selected {
    background: #2f4f3a !important;
    border-color: #2f4f3a !important;
    color: white !important;
    box-shadow: 0 8px 20px rgba(47, 79, 58, 0.25);
}

.date-number {
    font-size: 0.95rem;
    font-weight: 600;
}

.thread-badge {
    position: absolute;
    top: 3px;
    right: 3px;
    background: linear-gradient(135deg, #d35400 0%, #e67e22 100%);
    color: white;
    font-size: 0.65rem;
    padding: 2px 5px;
    border-radius: 6px;
    font-weight: 700;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    z-index: 2;
}

.date-cell.selected .thread-badge {
    background: white;
    color: #2f4f3a;
}

.thread-section {
    padding: 0;
    /* Let Thread component handle padding or keep it consistent */
    border: none;
    background: transparent;
    box-shadow: none;
}

@media (max-width: 950px) {
    .static-container {
        grid-template-columns: 1fr;
        grid-template-rows: auto;
        height: auto;
    }
}
</style>