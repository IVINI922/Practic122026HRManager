<template>
  <div class="app">
    <header class="topbar">
      <div class="brand">
        <div class="logo">HR AI</div>
      </div>
      <div class="topbar-btns">
        <button>Шаблоны писем</button>
        <button>Создать вакансию</button>
        <button>Добавить резюме</button>
      </div>
    </header>

    <div class="layout">
      <aside class="sidebar">
        <div class="sidebar-title">Вакансии</div>
        <ul class="vacancies-ul">
          <li v-for="v in vacancies" 
            :key="v.id" 
            class="vacancy"
            :class="{active: v.id === selectedId}"
            @click="selectedId = v.id"
          >
            <div class="vacancy-name">{{ v.title }}</div>
            <div class="vacancy-data">
              <div class=company>{{ v.company }}</div>
            </div>
            <div class="vacancy-stats">
              <div>{{ candidatesFor(v.id).length }} кандидатов</div>
            </div>
          </li>
        </ul>
      </aside>
      <main>
        <div class="curr-vacancy-header">
          <h1>{{ currVacancy.title }}</h1>
          <div class="sub">
            {{currVacancy.company}} | {{currVacancy.location}} | {{currVacancy.salary}}
          </div>
          <div class="curr-vacancy-filters">
            <div class="chips">
              <span v-for="t in currVacancy.theses" :key="t" class="curr-vacancy-filter">{{ t }}</span>
            </div>
            <div class="chips">
              <span v-for="f in currVacancy.filters" :key="f" class="curr-vacancy-filter">{{ f }}</span>
            </div>
          </div>
          <div class="curr-vacancy-actions">
            <button>Загрузить резюме</button>
            <button>Использовать анализатор ИИ</button>
            <button>Отправить письма</button>
            <button>Редактировать</button>
            <button>Удалить</button>
          </div>
        </div>
        <div class="candidates-header">
          <div class="candidates-title">Кандидаты ({{ filteredCandidates.length }})</div>
          <div class="tabs">
            <button v-for="t in tabs"
                    :key="t.key"
                    :class="{ active: tab === t.key }"
                    @click="tab = t.key"
            >
            {{ t.label }} {{ countByTab(t.key) }}
          </button>
          </div>
        </div>
        <div class="candidates-div">
          <div v-if="filteredCandidates.length === 0" class="empty">
            Здесь пока пусто
          </div>
          <div v-for="c in filteredCandidates" :key="c.id" class="candidate">
            <div class="candidate-main">
              <div class="candidate-name">{{ c.name }}</div>
              <div class="score">{{ c.score }}</div>
            </div>
            <div class="candidate-sub">{{ c.position }} | {{ c.experience }}</div>
            <div class="skills">
              <span v-for="s in c.matched" :key="s" class="chip chip-green">{{ s }}</span>
              <span v-for="s in c.missing" :key="s" class="chip chip-red">{{ s }}</span>
            </div>
            <div class="reason">{{ c.reason }}</div>

            <div class="candidate-actions">
              <button class="btn small" @click="openLetter(c)">Письмо</button>
              <button class="btn small success" @click="setStatus(c, 'invited')">Пригласить</button>
              <button class="btn small success" @click="setStatus(c, 'rejected')">Отказать</button>
              <div v-if="c.status" class="status" :class="'status-' + c.status">
                {{ statusLabel(c.status) }}
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>

    <div v-if="letter.candidate" class="modal-backdrop" @click.self="closeLetter">
      <div class="modal">
        <div class="modal-header">
          <div>
            <div class="modal-title">Сопроводительное письмо</div>
            <div class="modal-sub">Кандидат: {{ letter.candidate.name }}</div>
          </div>
          <button class="icon-btn" @click="closeLetter">✕</button>
        </div>

        <label class="label">Шаблон</label>
        <select v-model="letter.template" class="select">
          <option>Сопроводительное</option>
          <option>Рекомендательное для ЛПР</option>
          <option>Приглашение на интервью</option>
        </select>

        <label class="label">Текст</label>
        <textarea v-model="letter.text" class="textarea" rows="10"></textarea>

        <div class="modal-footer">
          <div class="send-row">
            <span class="send-label">Отправить через:</span>
            <button class="chip-btn">hh</button>
            <button class="chip-btn">Telegram</button>
            <button class="chip-btn">WhatsApp</button>
            <button class="chip-btn">Email</button>
          </div>
          <div class="modal-buttons">
            <button class="btn" @click="closeLetter">Отмена</button>
            <button class="btn primary" @click="sendLetter">Отправить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'

/* ---------- Мок-данные ---------- */
const vacancies = ref([
  {
    id: 1,
    title: 'Senior Frontend Developer',
    company: 'Ozon Tech',
    status: 'В работе',
    location: 'Москва · удалённо',
    salary: '250 000 – 350 000 ₽',
    theses: ['Vue 3 / Composition API', 'TypeScript', 'Опыт 5+ лет', 'Английский B2+'],
    filters: ['Опыт от 5 лет', 'Vue или React', 'Не агентство'],
  },
  {
    id: 2,
    title: 'Менеджер по продажам',
    company: 'Skyeng',
    status: 'В работе',
    location: 'Санкт-Петербург · офис',
    salary: '120 000 – 180 000 ₽',
    theses: ['B2B-продажи', 'Опыт 3+ года', 'CRM', 'Английский B1'],
    filters: ['Опыт от 3 лет', 'B2B', 'Готовность к звонкам'],
  },
  {
    id: 3,
    title: 'Product Designer',
    company: 'Яндекс',
    status: 'Приостановлена',
    location: 'Удалённо',
    salary: '200 000 – 280 000 ₽',
    theses: ['Figma', 'UX-исследования', 'Портфолио'],
    filters: ['Портфолио обязательно', 'Опыт от 4 лет'],
  },
])

const candidates = ref([
  {
    id: 1, vacancyId: 1, name: 'Анна Смирнова', position: 'Senior Frontend',
    experience: '6 лет', score: 94,
    matched: ['Vue 3', 'TypeScript', 'B2 English'], missing: [],
    reason: 'Полностью соответствует: 6 лет опыта, стек совпадает, английский подтверждён.',
    status: null,
  },
  {
    id: 2, vacancyId: 1, name: 'Иван Петров', position: 'Frontend Developer',
    experience: '4 года', score: 71,
    matched: ['Vue 3', 'TypeScript'], missing: ['Английский B2'],
    reason: 'Хороший стек, но опыта 4 года вместо 5+ и английский не подтверждён.',
    status: null,
  },
  {
    id: 3, vacancyId: 1, name: 'Мария Козлова', position: 'React Developer',
    experience: '7 лет', score: 45,
    matched: ['TypeScript', 'Опыт 7 лет'], missing: ['Vue', 'Английский'],
    reason: 'Сильный разработчик, но основной стек — React, а не Vue.',
    status: null,
  },
  {
    id: 4, vacancyId: 2, name: 'Олег Новиков', position: 'Account Manager',
    experience: '5 лет', score: 88,
    matched: ['B2B', 'CRM', 'Опыт 5 лет'], missing: [],
    reason: 'Опыт в B2B-продажах, работа с CRM, соответствует всем фильтрам.',
    status: null,
  },
  {
    id: 5, vacancyId: 2, name: 'Елена Морозова', position: 'Sales Manager',
    experience: '2 года', score: 38,
    matched: ['CRM'], missing: ['Опыт 3+ года', 'B2B'],
    reason: 'Не хватает опыта и опыта B2B-продаж.',
    status: null,
  },
])

/* ---------- Состояние ---------- */
const selectedId = ref(1)
const tab = ref('all')
const tabs = [
  { key: 'all', label: 'Все' },
  { key: 'suitable', label: 'Подходят' },
  { key: 'not', label: 'Не подходят' },
]

/* ---------- Производные данные ---------- */
const currVacancy = computed(
  () => vacancies.value.find(v => v.id === selectedId.value) || vacancies.value[0]
)

const candidatesFor = id => candidates.value.filter(c => c.vacancyId === id)
const isSuitable = c => c.score >= 70

const countByTab = key => {
  const list = candidatesFor(selectedId.value)
  if (key === 'all') return list.length
  if (key === 'suitable') return list.filter(isSuitable).length
  return list.filter(c => !isSuitable(c)).length
}

const filteredCandidates = computed(() => {
  const list = candidatesFor(selectedId.value)
  if (tab.value === 'suitable') return list.filter(isSuitable)
  if (tab.value === 'not') return list.filter(c => !isSuitable(c))
  return list
})


const scoreClass = score => (score >= 70 ? 'high' : score >= 40 ? 'mid' : 'low')

const setStatus = async function (c, status) { 
  c.status = status
  if(c.status == 'invited') {

  }
  else if(c.status == 'rejected') {

  }
}
const statusLabel = s => (s === 'invited' ? '✓ Приглашён' : s === 'rejected' ? '✕ Отказ отправлен' : '')



// письмо
const letter = reactive({ candidate: null, template: 'Сопроводительное', text: '' })

const buildLetter = (c, template) => {
  const v = currVacancy.value
  const skills = c.matched.join(', ') || 'в этой сфере'

  if (template === 'Рекомендательное для ЛПР') {
    return `Коллеги, добрый день!

Рекомендую кандидата ${c.name} на вакансию «${v.title}».

Релевантность: ${c.score}%.
Сильные стороны: ${skills}.
${c.reason}

Резюме прилагаю. Готов(а) организовать интервью.`
  }

  if (template === 'Приглашение на интервью') {
    return `Здравствуйте, ${c.name}!

Спасибо за отклик на вакансию «${v.title}» в ${v.company}.
Мы посмотрели ваше резюме — оно очень релевантно (${c.score}%), и хотим пригласить вас на знакомство.

Когда вам удобно созвониться на этой неделе?`
  }

  return `Здравствуйте, ${c.name}!

Меня зовут Анна, я рекрутер ${v.company}.
Мы ищем ${v.title} — и ваш опыт (${skills}) выглядит очень подходящим.

${c.reason}

Будет удобно обсудить детали на коротком созвоне?`
}

const openLetter = c => {
  letter.candidate = c
  letter.text = buildLetter(c, letter.template)
}

const closeLetter = () => { letter.candidate = null }

const sendLetter = () => {
  if (letter.candidate) letter.candidate.status = 'invited'
  closeLetter()
}

watch(
  () => letter.template,
  t => { if (letter.candidate) letter.text = buildLetter(letter.candidate, t) }
)
</script>

<style scoped>
.app {
  --bg: #f4f5f7;
  --panel: #ffffff;
  --border: #e5e7eb;
  --text: #1f2937;
  --muted: #6b7280;
  --primary: #2563eb;
  --green: #16a34a;
  --red: #dc2626;
  --radius: 10px;
}
* {
  box-sizing: border-box;
  color: var(--text);
}
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
  font-size: 14px;
}
.topbar {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: var(--panel);
  border-bottom: 1px solid var(--border);
}
.logo {
  font-weight: 700;
  font-size: 16px;
  color: var(--primary);
}
.topbar-btns {
  display: flex;
  gap: 8px;
}

button {
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--panel);
  font: inherit;
  cursor: pointer;
  transition: background 0.15s;
  /* color: var(--text); */

}

button:hover {
  background: rgb(228, 228, 228);
}

.layout {
  flex: 1;
  display: flex;
  flex-direction: row;
  min-height: 0;
}

.sidebar {
  width: 300px;
  flex-shrink: 0;
  border-right: 1px solid var(--border);
  background: var(--panel);
  overflow-y: auto;
  padding: 12px;
}

main {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

.vacancies-ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.vacancy {
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}

.vacancy:hover {
  background: rgb(228, 228, 228)
}

.vacancy.active {
  border-color: var(--primary);
  background: rgb(228, 228, 228);
}

.vacancy-name {
  font-weight: 600px;
  margin-bottom: 4px;
}

.vacancy-data, .vacancy-stats {
  color: var(--muted);
  font-size: 12px;
}


.curr-vacancy-header {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  margin-bottom: 16px;
}

.curr-vacancy-header h1 {
  margin: 0 0 4px;
  font-size: 20px;
}

.curr-vacancy-header .sub {
  color: var(--muted);
  margin-bottom: 12px;
}

</style>

