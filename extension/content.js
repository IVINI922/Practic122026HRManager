(() => {
  const url = location.href;
  const token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJoYW5uYS5ockBleGFtcGxlLmNvbSIsImV4cCI6MTc5NjkxNjkyM30.ep0X8NlhfolwvIkTiIOCrg6R_ZN2DH6iTLIEKoimsgo";

  const u = new URL(location.href);
  const isHH = u.hostname === 'hh.ru' || u.hostname.endsWith('.hh.ru');

  let pageType = null;
  if (isHH && /^\/resume\/[^/?#]+/.test(u.pathname)) pageType = 'resume';
  else if (isHH && /^\/vacancy\/\d+/.test(u.pathname)) pageType = 'vacancy';
  if (!pageType) return;


  const DEMO_VACANCIES = [
    { id: '1', title: 'Frontend-разработчик' },
    { id: '2', title: 'Менеджер по продажам' },
    { id: '3', title: 'HR-специалист' }
  ];

  const getTitle = () => {
    const h1 = document.querySelector('h1');
    return (h1?.innerText || document.title).trim().replace(/\s+/g, ' ');
  };
  const getDescription = () => {
    const h1 = document.querySelector('h1');
    return (h1?.innerText || document.title).trim().replace(/\s+/g, ' ');
  };

  const btn = document.createElement('button');
  btn.className = 'hhh-fab';
  btn.textContent = pageType === 'resume'
    ? '＋ Добавить кандидата'
    : '＋ Добавить вакансию';
  btn.onclick = () => {
    if (pageType === 'vacancy') openVacancyModal();
    else openResumeModal(DEMO_VACANCIES);
  };
  document.body.appendChild(btn);

  function openVacancyModal() {
    openModal({
      title: 'Новая вакансия',
      body: `
        <label>Название вакансии</label>
        <input id="hhh-title" value="${esc(getTitle())}" />
        <label>Описание</label>
        <input id="hhh-description" value="${esc(getTitle())}" />
        <label>Требования</label>
        <input id="hhh-requirements" value="" />
      `,
      onSave: async (root) => {
        const title = root.querySelector('#hhh-title').value.trim();
        const description = root.querySelector('#hhh-description').value.trim();
        const requirements = root.querySelector('#hhh-requirements').value.trim();
        if (!title) return alert('Введите название');
        if (!token) {
          return alert("Неправильно")
        }

        chrome.runtime.sendMessage(
        {
          type: 'proxy-request',
          url: 'http://localhost:8000/api/vacancies/',
          options: {
            method: 'POST',
            headers: {
              'Accept': 'application/json',
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`,
            },
            body: JSON.stringify({
              title,
              description,
              requirements
            }),
          },
        },
        (response) => {
            if (chrome.runtime.lastError) {
              console.error(chrome.runtime.lastError.message);
              alert("Ошибка")
              return;
            }
            if (response?.ok) {
              alert("Вакансия добавлена")
            } else {
              alert("Ошибка")
            }
          }
        );
      }
    });
  }


  function openResumeModal(vacancies) {
    openModal({
      title: 'Новый кандидат',
      body: `
        <label>Имя кандидата</label>
        <input id="hhh-name" value="${esc(getTitle())}" />
        <label>Резюме:</label>
        <textarea id="hhh-resume_text" rows=10 style="width: 100%" >${esc(getTitle())}</textarea>
        <label>Телефон:</label>
        <input id="hhh-phone" value="78888888888" />
        <label>Email:</label>
        <input id="hhh-email" value="example@gmail.com" />
      `,
      onSave: (root) => {
        const name = root.querySelector('#hhh-name').value.trim();
        const phone = root.querySelector('#hhh-phone').value.trim();
        const email = root.querySelector('#hhh-email').value.trim();
        const resume_text = root.querySelector('#hhh-resume_text').value.trim();
        if (!name) return alert('Введите имя');

        chrome.runtime.sendMessage(
        {
          type: 'proxy-request',
          url: 'http://localhost:8000/api/candidates/',
          options: {
            method: 'POST',
            headers: {
              'Accept': 'application/json',
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`,
            },
            body: JSON.stringify({
              name,
              email,
              phone,
              resume_text
            }),
          },
        },
        (response) => {
            if (chrome.runtime.lastError) {
              console.error(chrome.runtime.lastError.message);
              alert("Ошибка")
              return;
            }
            if (response?.ok) {
              alert("Кандидат добавлен")
            } else {
              alert("Ошибка")
            }
          }
        );
      }
    });
  }


  function openModal({ title, body, onSave }) {
    const overlay = document.createElement('div');
    overlay.className = 'hhh-overlay';
    overlay.innerHTML = `
      <div class="hhh-modal">
        <h3>${title}</h3>
        ${body}
        <div class="hhh-actions">
          <button class="hhh-cancel">Отмена</button>
          <button class="hhh-ok">Сохранить</button>
        </div>
      </div>
    `;
    document.body.appendChild(overlay);
    overlay.querySelector('.hhh-cancel').onclick = () => overlay.remove();
    overlay.querySelector('.hhh-ok').onclick = () => {
      onSave(overlay);
      overlay.remove();
    };
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, c => (
      { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
    ));
  }
})();