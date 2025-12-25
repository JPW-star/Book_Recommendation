<template>
    <div class="static-container">
        <h1>통계</h1>

        <div class="calendar-section">
            <div class="calendar-header">
                <button @click="prevMonth" class="nav-btn">◀</button>
                <h2>{{ currentYear }}년 {{ currentMonth + 1 }}월</h2>
                <button @click="nextMonth" class="nav-btn">▶</button>
            </div>

            <div class="calendar">
                <div class="weekday" v-for="day in weekdays" :key="day">{{ day }}</div>
                <div v-for="date in calendarDates" :key="date.key" :class="['date-cell', {
                    'empty': date.isEmpty,
                    'today': date.isToday,
                    'has-thread': date.threadCount > 0,
                    'selected': date.isSelected
                }]" @click="selectDate(date)">
                    <span class="date-number">{{ date.day }}</span>
                    <span v-if="date.threadCount > 0" class="thread-badge">{{ date.threadCount }}</span>
                </div>
            </div>
        </div>

        <Thread :selectedDate="selectedDate" />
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
    // day에 0주면 지난달 마지막 날
    const lastDay = new Date(currentYear.value, currentMonth.value + 1, 0);
    const today = new Date();

    const dates = [];

    // 첫 주 빈 칸 추가
    for (let i = 0; i < firstDay.getDay(); i++) {
        dates.push({ isEmpty: true, key: `empty-${i}` });
    }

    // 날짜 추가
    for (let day = 1; day <= lastDay.getDate(); day++) {
        const dateStr = `${currentYear.value}-${String(currentMonth.value + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const threadCount = threadStore.myThreads.filter(thread =>
            thread.created_at && thread.created_at.startsWith(dateStr)
        ).length;

        const isToday = today.getFullYear() === currentYear.value &&
            today.getMonth() === currentMonth.value &&
            today.getDate() === day;

        const isSelected = selectedDate.value === dateStr;

        dates.push({
            day,
            dateStr,
            threadCount,
            isToday,
            isSelected,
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
}

h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #1a1a1a;
    margin: 0 0 30px 0;
    text-align: center;
}

.calendar-section {
    background: white;
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
    margin-bottom: 30px;
    max-width: 700px;
    margin-left: auto;
    margin-right: auto;
}

.calendar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
}

.calendar-header h2 {
    margin: 0;
    color: #1a1a1a;
    font-size: 1.3rem;
    font-weight: 600;
}

.nav-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 8px 20px;
    border-radius: 10px;
    cursor: pointer;
    font-size: 1rem;
    font-weight: 500;
    transition: all 0.3s ease;
    box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3);
}

.nav-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.calendar {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 6px;
}

.weekday {
    text-align: center;
    padding: 8px;
    font-weight: 600;
    font-size: 0.85rem;
    color: #667eea;
    background: #f8f9ff;
    border-radius: 8px;
}

.date-cell {
    position: relative;
    aspect-ratio: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1.5px solid #e9ecef;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
    background: white;
    min-height: 50px;
}

.date-cell.empty {
    border: none;
    cursor: default;
    background: transparent;
}

.date-cell:not(.empty):hover {
    border-color: #667eea;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.date-cell.today {
    background: linear-gradient(135deg, #e8f4fd 0%, #d4e9ff 100%);
    border-color: #667eea;
    font-weight: 700;
}

.date-cell.has-thread {
    background: linear-gradient(135deg, #fff9e6 0%, #ffe9b3 100%);
    border-color: #ffc107;
}

.date-cell.selected {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-color: #667eea;
    color: white;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.date-number {
    font-size: 0.95rem;
    font-weight: 600;
}

.thread-badge {
    position: absolute;
    top: 3px;
    right: 3px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
    color: white;
    font-size: 0.65rem;
    padding: 2px 5px;
    border-radius: 8px;
    font-weight: 700;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.date-cell.selected .thread-badge {
    background: white;
    color: #667eea;
}

.thread-list-section {
    background: white;
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.thread-list-section h3 {
    margin-top: 0;
    margin-bottom: 25px;
    color: #1a1a1a;
    font-size: 1.4rem;
    font-weight: 700;
    padding-bottom: 15px;
    border-bottom: 3px solid transparent;
    background: linear-gradient(to right, #667eea 0%, #764ba2 100%) left bottom no-repeat;
    background-size: 100px 3px;
}

.thread-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.thread-item {
    padding: 20px;
    border: 2px solid #f0f0f0;
    border-radius: 16px;
    transition: all 0.3s ease;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.thread-item:hover {
    border-color: #667eea;
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.15);
    transform: translateY(-2px);
}

.thread-item h4 {
    margin: 0 0 12px 0;
    color: #1a1a1a;
    font-size: 1.2rem;
    font-weight: 600;
}

.thread-content {
    color: #555;
    margin: 12px 0;
    line-height: 1.7;
    font-size: 0.95rem;
}

.thread-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 15px;
    padding-top: 15px;
    border-top: 1px solid #e9ecef;
    font-size: 0.9rem;
}

.thread-book {
    color: #667eea;
    font-weight: 600;
}

.thread-time {
    color: #999;
}

.no-threads {
    text-align: center;
    padding: 60px 20px;
    color: #aaa;
    font-size: 1.1rem;
}

@media (max-width: 768px) {
    .calendar-section {
        padding: 20px;
        max-width: 100%;
    }

    .calendar-header h2 {
        font-size: 1.1rem;
    }

    .nav-btn {
        padding: 6px 14px;
        font-size: 0.9rem;
    }

    .calendar {
        gap: 4px;
    }

    .weekday {
        padding: 6px;
        font-size: 0.75rem;
    }

    .date-cell {
        min-height: 40px;
    }

    .date-number {
        font-size: 0.85rem;
    }

    .thread-badge {
        font-size: 0.6rem;
        padding: 1px 4px;
        top: 2px;
        right: 2px;
    }

    .thread-list-section {
        padding: 20px;
    }

    .thread-item {
        padding: 16px;
    }

    h1 {
        font-size: 1.6rem;
    }
}
</style>