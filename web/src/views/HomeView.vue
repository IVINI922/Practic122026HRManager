<template>
  <div class="app">
    <header class="topbar">
      <div class="brand">
        <div class="logo">HR AI</div>
      </div>
      <div class="topbar-btns">
        <button @click="router.push('/profile')">Профиль</button>
        <button @click="router.push('/templates')">Шаблоны писем</button>
        <button @click="router.push('/create_vacancy')">Создать вакансию</button>
      </div>
    </header>

    <div class="layout">
      <aside class="sidebar">
        <div class="sidebar-title">Вакансии</div>
        <ul class="vacancies-ul">
          <li v-for="v in vacancies" :key="v.id" class="vacancy" :class="{active: v.id === selectedId}" @click="selectedId = v.id">
            <div class="vacancy-name">{{ v.title }}</div>
          </li>
        </ul>
        <div v-if="!vacancies.length" class="empty">Вакансий нет</div>
      </aside>
      <main>
        <div class="curr-vacancy-header" v-if="currVacancy">
          <h1>{{ currVacancy.title }}</h1>
          <div class="sub">open</div>
          <div class="curr-vacancy-actions">
            <button @click="router.push('/create_candidate')">Добавить кандидата</button>
            <button @click="runAI">Использовать анализатор ИИ</button>
          </div>
          <div class="sub">{{ currVacancy.description }}</div>
          <div class="sub">{{ currVacancy.requirements }}</div>
        </div>
        <div class="candidates-header">
          <div class="candidates-title">Кандидаты ({{ filteredCandidates.length }})</div>
          <div class="tabs">
            <button v-for="t in tabs" :key="t.key" :class="{ active: tab === t.key }" @click="tab = t.key">
              {{ t.label }} ({{ countByTab(t.key) }})
            </button>
          </div>
        </div>
        <div class="candidates-div">
          <div v-if="filteredCandidates.length === 0" class="empty">Здесь пока пусто</div>
          <div v-for="c in filteredCandidates" :key="c.id" class="candidate">
            <div class="candidate-main">
              <div class="candidate-name">{{ c.candidate_name }}</div>
              <div class="score">{{ Math.round(c.score || 0) }}%</div>
            </div>
            <div class="candidate-sub">{{ c.ai_summary }}</div>
            <div class="candidate-actions">
              <button class="btn" @click="openLetter(c)">Отправить письмо</button>
              <div v-if="c.status" class="status" :class="'status-' + c.status">{{ statusLabel(c.status) }}</div>
            </div>
          </div>
        </div>
      </main>
    </div>

    <div v-if="letter.application" class="modal-backdrop" @click.self="closeLetter">
      <div class="modal">
        <div class="modal-header">
          <div>
            <div class="modal-title">Сопроводительное письмо</div>
            <div class="modal-sub">Кандидат: {{ letter.candidate_name }}</div>
          </div>
          <button class="icon-btn" @click="closeLetter">✕</button>
        </div>
        <label class="label">Шаблон</label>
        <select v-model="letter.type" class="select"><option value="invite">Письмо о принятии</option><option value="reject">Письмо об отказе</option></select>
        <label class="label">Текст</label>
        <textarea v-model="letter.text" class="textarea" rows="10"></textarea>
        <div class="modal-footer">
          <div class="send-row"><span class="send-label">Отправить через:</span><button class="chip-btn">hh</button><button class="chip-btn">Telegram</button><button class="chip-btn">WhatsApp</button><button class="chip-btn">Email</button></div>
          <div class="modal-buttons"><button class="btn" @click="closeLetter">Отмена</button><button class="btn primary" @click="sendLetter">Отправить</button></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const vacancies = ref([])
const selectedId = ref(null)
const tab = ref('all')
const tabs = [{ key: 'all', label: 'Все' }, { key: 'suitable', label: 'Подходят' }, { key: 'not', label: 'Не подходят' }]
const letter = ref({ application: null, candidate_name: '', type: 'invite', text: '' })
const candidatesForVacancy = ref([])
const allCandidates = ref([])

const isSuitable = c => (c.score || 0) >= 70
const statusLabel = s => (s === 'invited' ? '✓ Приглашён' : s === 'rejected' ? '✕ Отказ отправлен' : '')
const currVacancy = computed(() => vacancies.value.find(v => v.id === selectedId.value) || null)

const fetchVacancies = async () => {
  vacancies.value = await request.get('/vacancies/')
  if (vacancies.value.length && !selectedId.value) selectedId.value = vacancies.value[0].id
}

const fetchApplications = async () => {
  if (!selectedId.value) return
  candidatesForVacancy.value = await request.get(`/applications/vacancy/${selectedId.value}`)
}


const fetchAllCandidates = async () => {
  allCandidates.value = await request.get(`/candidates`, {
    headers: { 'Authorization': 'Bearer ' + localStorage.getItem('token') }
  })
}


const candidatesForDisplay = computed(() => {
  const withApp = candidatesForVacancy.value
  const appliedIds = new Set(withApp.map(a => a.candidate_id))
  const withoutApp = allCandidates.value
    .filter(c => !appliedIds.has(c.id))
    .map(c => ({
      id: 'pending-' + c.id,
      candidate_id: c.id,
      candidate_name: c.name,
      score: null,
      status: null,
      ai_summary: null,
      _pending: true,
    }))
  return [...withApp, ...withoutApp]
})


const evaluateOne = async (c) => {
  if (!selectedId.value) return
  try {
    await request.post(`/applications/evaluate/${selectedId.value}/${c.candidate_id}`)
    await fetchApplications()
  } catch {}
}

const runAI = async () => {
  if (!selectedId.value) return
  const appliedIds = new Set(candidatesForVacancy.value.map(a => a.candidate_id))
  const pending = allCandidates.value.filter(c => !appliedIds.has(c.id))
  for (const c of pending) {
    try {
      await request.post(`/applications/evaluate/${selectedId.value}/${c.id}`)
    } catch {}
  }
  await fetchApplications()
}

watch(selectedId, () => { fetchApplications() })

const filteredCandidates = computed(() => {
  const list = candidatesForDisplay.value
  if (tab.value === 'suitable') return list.filter(c => !c._pending && isSuitable(c))
  if (tab.value === 'not')      return list.filter(c => !c._pending && !isSuitable(c))
  return list
})

const countByTab = key => {
  const list = candidatesForDisplay.value
  if (key === 'all') return list.length
  if (key === 'suitable') return list.filter(c => !c._pending && isSuitable(c)).length
  return list.filter(c => !c._pending && !isSuitable(c)).length
}

const openLetter = c => { letter.value = { application: c.id, candidate_name: c.candidate_name, type: 'invite', text: '' } }
const closeLetter = () => { letter.value.application = null }

const sendLetter = async () => {
  try {
    await request.post(`/letters/generate/${letter.value.application}`, null, { params: { letter_type: letter.value.type } })
    closeLetter()
    await fetchApplications()
  } catch { alert('Не удалось') }
}




const templates = ref([])
const fetchTemplates = async () => {
  templates.value = await request.get('/letters/templates/')
}


const init = async () => {
  await fetchVacancies()
  await fetchAllCandidates()
  await fetchApplications()
  await fetchTemplates()
}




const applyTemplate = (type) => {
  const tType = type[0] === 'invite' ? 'Приглашение' : 'Отказ'
  const t = templates.value.find((x) => x.type == tType)
  letter.value.text = t.content
}

watch(() => [letter.value.type], (type) => applyTemplate(type))

init()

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

.curr-vacancy-filters {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.curr-vacancy-actions {
  display: flex;
  gap: 8px;
}

/* candidates header */
.candidates-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.candidates-title {
  font-size: 16px;
  font-weight: 600px;
}

.tabs {
  display: flex;
  gap: 4px;
}

.tabs button.active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}


/* candidate */
.candidates-div {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.candidate {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px 16px;
}

.candidate-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.candidate-name {
  font-size: 15px;
}

.score {
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 8px;
  background:  #eef2ff;
  color: var(--primary);
}

.candidate-sub { 
  color: var(--muted); 
  font-size: 13px; 
  margin: 4px 0 8px;
}
.skills { 
  display: flex; 
  gap: 6px; 
  flex-wrap: wrap; 
  margin-bottom: 8px;
}
.chip {
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 12px;
}

.chip-green { 
  background: #d7f8e2; 
  color: var(--green); 
}
.chip-red { 
  background: #f8d7d7; 
  color: var(--red); 
}


.reason { 
  color: var(--muted);
  font-size: 13px;
  margin-bottom: 12px;
}

.candidate-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

/* candidates btns and statuses */

.btn.success { 
  border-color: #d7f8e2; 
  color: var(--green);
}
.btn.reject { 
  border-color: #f8d7d7; 
  color: var(--red);
}
.btn.primary {
  background: var(--primary);
  color: #fff;
}

.status {
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
}
.status-invited  {
  background: #d7f8e2;
  color: var(--green);
}
.status-rejected {
  background: #f8d7d7;
  color: var(--red);
}


/* letter */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  justify-content: center; /* horizontally */
  align-items: center; /* vertically */
  padding: 20px;
  z-index: 100;
}

.modal {
  width: 100%;
  max-width: 560px;
  background: var(--panel);
  border-radius: var(--radius);
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;  /* prevented the right close btn from stretching down*/
}

.modal-title {
  font-weight: 600;
  font-size: 16px; 
}
.modal-sub {
  color: var(--muted);
  font-size: 13px;
}

.label {
  font-size: 13px;
  color: var(--muted); 
  margin-top: 4px; 
}

.select, .textarea {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font: inherit;
}

.modal-footer {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 4px;
}

.send-row {
  display: flex;
  gap: 10px;
  align-items: center;
}

.modal-buttons {
  display: flex;
  gap: 8px;
  align-items: center;
}

</style>

