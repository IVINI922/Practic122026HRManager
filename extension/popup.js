// Демо-данные, никакого хранилища
const VACANCIES = [
  { id: '1', title: 'Frontend-разработчик', url: 'https://hh.ru/vacancy/1' },
  { id: '2', title: 'Менеджер по продажам', url: 'https://hh.ru/vacancy/2' },
  { id: '3', title: 'HR-специалист', url: 'https://hh.ru/vacancy/3' }
];

const CANDIDATES = [
  { id: 'a', name: 'Иван Иванов — React', url: 'https://hh.ru/resume/a', vacancyId: '1' },
  { id: 'b', name: 'Мария Петрова — Sales', url: 'https://hh.ru/resume/b', vacancyId: '2' },
  { id: 'c', name: 'Анна Сидорова — HR', url: 'https://hh.ru/resume/c', vacancyId: '3' }
];

const vacEl = document.getElementById('vacancies');
vacEl.innerHTML = VACANCIES.map(v => {
  const count = CANDIDATES.filter(c => c.vacancyId === v.id).length;
  return `<li>
    <a href="${v.url}" target="_blank">${esc(v.title)}</a><br>
    <span class="muted">кандидатов: ${count}</span>
  </li>`;
}).join('');

const candEl = document.getElementById('candidates');
candEl.innerHTML = CANDIDATES.map(c => {
  const v = VACANCIES.find(x => x.id === c.vacancyId);
  return `<li>
    <a href="${c.url}" target="_blank">${esc(c.name)}</a><br>
    <span class="muted">→ ${esc(v ? v.title : '—')}</span>
  </li>`;
}).join('');

function esc(s) {
  return String(s).replace(/[&<>"']/g, c => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
  ));
}