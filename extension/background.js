chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type !== 'proxy-request') return;

  fetch(message.url, message.options)
    .then(async (res) => {
      let data;
      const text = await res.text();
      try {
        data = text ? JSON.parse(text) : null;
      } catch {
        data = text;
      }
      sendResponse({
        ok: res.ok,
        status: res.status,
        data,
      });
    })
    .catch((err) => {
      sendResponse({ ok: false, status: 0, error: String(err) });
    });
  return true;
});