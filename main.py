from kivy.app import App
from kivy.uix.widget import Widget
from kivy.clock import Clock
from jnius import autoclass

WebView = autoclass('android.webkit.WebView')
WebViewClient = autoclass('android.webkit.WebViewClient')
activity = autoclass('org.kivy.android.PythonActivity').mActivity

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: sans-serif; }
  body { background: #0D1117; color: #FFF; padding: 16px; }
  .header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 14px; border-bottom: 1px solid #30363D; margin-bottom: 16px; }
  .title { font-size: 20px; font-weight: bold; color: #58A6FF; }
  .add-btn { background: #238636; color: #FFF; border: none; padding: 8px 14px; border-radius: 10px; font-size: 14px; font-weight: bold; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .card { background: #161B22; border: 1px solid #30363D; border-radius: 14px; padding: 14px; height: 135px; display: flex; flex-direction: column; justify-content: space-between; }
  .card-top { display: flex; justify-content: space-between; align-items: center; }
  .icon-box { width: 40px; height: 40px; background: #21262D; border-radius: 10px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
  .icon-box img { width: 28px; height: 28px; object-fit: contain; }
  .fallback-letter { font-size: 18px; font-weight: bold; color: #58A6FF; }
  .del-btn { background: none; border: none; color: #8B949E; font-size: 16px; padding: 4px; }
  .card-title { font-size: 15px; font-weight: bold; }
  .card-url { font-size: 10px; color: #8B949E; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .modal-bg { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.8); align-items: center; justify-content: center; padding: 20px; }
  .modal { background: #161B22; border: 1px solid #30363D; border-radius: 16px; padding: 18px; width: 100%; max-width: 340px; }
  .modal input { width: 100%; padding: 10px; margin: 8px 0; border-radius: 8px; border: 1px solid #30363D; background: #0D1117; color: #FFF; }
  .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 10px; }
</style>
</head>
<body>
<div class="header">
  <div class="title">HyperWork Lab</div>
  <button class="add-btn" onclick="openModal()">+ Портал</button>
</div>
<div class="grid" id="grid"></div>

<div class="modal-bg" id="modal">
  <div class="modal">
    <h3>Добавить Start Parameter</h3>
    <input type="text" id="pName" placeholder="Название">
    <input type="text" id="pUrl" placeholder="https://...">
    <div class="modal-actions">
      <button onclick="closeModal()" style="background:#21262D;color:#FFF;border:none;padding:8px 12px;border-radius:8px;">Отмена</button>
      <button onclick="savePortal()" class="add-btn">Сохранить</button>
    </div>
  </div>
</div>

<script>
  const DEFAULT_PORTALS = [
    {title: "YouTube TV", url: "https://youtube.com"},
    {title: "VK Видео", url: "https://vk.com"},
    {title: "RuTube", url: "https://rutube.ru"},
    {title: "Web Поиск", url: "https://ya.ru"}
  ];

  function getPortals() {
    const saved = localStorage.getItem('hwl_portals');
    return saved ? JSON.parse(saved) : DEFAULT_PORTALS;
  }

  function render() {
    const list = getPortals();
    const grid = document.getElementById('grid');
    grid.innerHTML = '';
    list.forEach((item, i) => {
      let domain = '';
      try { domain = new URL(item.url).hostname.replace(/^www\./, ''); } catch(e) {}
      const iconUrl = domain ? 'https://yandex.net' + domain + '?size=120' : '';
      const firstLetter = (item.title || 'W')[0].toUpperCase();
      const card = document.createElement('div');
      card.className = 'card';
      card.onclick = () => { window.location.href = item.url; };
      card.innerHTML = `
        <div class="card-top">
          <div class="icon-box">
            ${iconUrl
              ? `<img src="${iconUrl}" onerror="this.outerHTML='<span class=fallback-letter>${firstLetter}</span>'">`
              : `<span class="fallback-letter">${firstLetter}</span>`
            }
          </div>
          <button class="del-btn" onclick="event.stopPropagation(); delPortal(${i})">✕</button>
        </div>
        <div>
          <div class="card-title">${item.title}</div>
          <div class="card-url">${item.url}</div>
        </div>
      `;
      grid.appendChild(card);
    });
  }

  function openModal() { document.getElementById('modal').style.display = 'flex'; }
  function closeModal() { document.getElementById('modal').style.display = 'none'; }

  function savePortal() {
    const title = document.getElementById('pName').value.trim();
    let url = document.getElementById('pUrl').value.trim();
    if (!title || !url) return;
    if (!url.startsWith('http')) url = 'https://' + url;
    const list = getPortals();
    list.push({title, url});
    localStorage.setItem('hwl_portals', JSON.stringify(list));
    document.getElementById('pName').value = '';
    document.getElementById('pUrl').value = '';
    closeModal();
    render();
  }

  function delPortal(i) {
    const list = getPortals();
    list.splice(i, 1);
    localStorage.setItem('hwl_portals', JSON.stringify(list));
    render();
  }

  render();
</script>
</body>
</html>
"""

class HWLApp(App):
    def build(self):
        Clock.schedule_once(self.create_webview, 0)
        return Widget()

    def create_webview(self, *args):
        webview = WebView(activity)
        settings = webview.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        webview.setWebViewClient(WebViewClient())
        webview.loadDataWithBaseURL("https://hwl.local", HTML_CONTENT, "text/html", "UTF-8", None)
        activity.setContentView(webview)

if __name__ == '__main__':
    HWLApp().run()
