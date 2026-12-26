import webview
import json
import os
from urllib.parse import urlparse

CONFIG_FILE = "hwl_portals.json"

DEFAULT_PORTALS = [
    {"title": "YouTube TV", "url": "https://youtube.com", "color": "#FF0000"},
    {"title": "VK Видео", "url": "https://vk.com", "color": "#0077FF"},
    {"title": "RuTube", "url": "https://rutube.ru", "color": "#00A8E8"},
    {"title": "Web Поиск", "url": "https://ya.ru", "color": "#FFCC00"},
]

def load_portals():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return list(DEFAULT_PORTALS)
    return list(DEFAULT_PORTALS)

def save_portals(portals):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(portals, f, ensure_ascii=False, indent=4)

class HWLApi:
    def __init__(self):
        self.window = None

    def get_portals(self):
        return load_portals()

    def add_portal(self, title, url):
        portals = load_portals()
        url = url.strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        portals.append({
            "title": title.strip(),
            "url": url,
            "color": "#58A6FF"
        })
        save_portals(portals)
        return portals

    def delete_portal(self, index):
        portals = load_portals()
        if 0 <= index < len(portals):
            portals.pop(index)
            save_portals(portals)
        return portals

    def open_portal(self, title, url):
        # Создаём дочернее окно-плеер HWL для сайта, чтобы сохранить кнопку возврата
        webview.create_window(
            f"HyperWork Lab — {title}",
            url,
            width=1150,
            height=720,
            background_color="#0D1117"
        )

HTML_UI = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', sans-serif; }
  body {
    background-color: #0D1117;
    color: #FFFFFF;
    padding: 20px;
    user-select: none;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 15px;
    border-bottom: 1px solid #30363D;
    margin-bottom: 20px;
  }
  .logo-box { display: flex; align-items: center; gap: 12px; }
  .logo-icon {
    width: 38px; height: 38px;
    background: linear-gradient(135deg, #58A6FF, #1F6FEB);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-weight: bold; font-size: 18px;
  }
  .title { font-size: 20px; font-weight: 700; }
  .subtitle { font-size: 12px; color: #8B949E; }
  .add-btn {
    background: #238636;
    color: white;
    border: none;
    padding: 10px 16px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: 0.2s;
  }
  .add-btn:hover { background: #2EA043; }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
    gap: 14px;
  }
  .card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 16px;
    padding: 16px;
    height: 150px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    cursor: pointer;
    transition: transform 0.15s, border-color 0.15s, background 0.15s;
    position: relative;
  }
  .card:hover {
    transform: translateY(-3px);
    border-color: #58A6FF;
    background: #1C2128;
  }
  .card-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  .favicon-wrap {
    width: 46px; height: 46px;
    background: #21262D;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    overflow: hidden;
  }
  .favicon-wrap img { width: 32px; height: 32px; object-fit: contain; }
  .fallback-letter { font-size: 20px; font-weight: bold; color: #58A6FF; }
  .del-btn {
    background: transparent;
    border: none;
    color: #8B949E;
    font-size: 16px;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 6px;
  }
  .del-btn:hover { color: #FF7B72; background: rgba(255,123,114,0.1); }
  .card-title { font-size: 16px; font-weight: 600; margin-bottom: 3px; }
  .card-url {
    font-size: 11px;
    color: #8B949E;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Модальное окно */
  .modal-bg {
    display: none;
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.75);
    align-items: center; justify-content: center;
  }
  .modal {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 16px;
    padding: 20px;
    width: 340px;
  }
  .modal h3 { margin-bottom: 14px; font-size: 18px; }
  .modal input {
    width: 100%;
    padding: 10px 12px;
    margin-bottom: 12px;
    border-radius: 8px;
    border: 1px solid #30363D;
    background: #0D1117;
    color: white;
    font-size: 14px;
  }
  .modal-actions { display: flex; justify-content: flex-end; gap: 10px; }
  .btn-cancel {
    background: #21262D; color: #C9D1D9;
    border: none; padding: 8px 14px; border-radius: 8px; cursor: pointer;
  }
</style>
</head>
<body>

<div class="header">
  <div class="logo-box">
    <div class="logo-icon">HWL</div>
    <div>
      <div class="title">HyperWork Lab</div>
      <div class="subtitle">Media Station Launcher</div>
    </div>
  </div>
  <button class="add-btn" onclick="openModal()">+ Добавить</button>
</div>

<div class="grid" id="grid"></div>

<div class="modal-bg" id="modal">
  <div class="modal">
    <h3>Start Parameter (URL)</h3>
    <input type="text" id="pName" placeholder="Название (например: Кинопоиск)">
    <input type="text" id="pUrl" placeholder="Ссылка (https://...)">
    <div class="modal-actions">
      <button class="btn-cancel" onclick="closeModal()">Отмена</button>
      <button class="add-btn" onclick="savePortal()">Сохранить</button>
    </div>
  </div>
</div>

<script>
  function getDomain(url) {
    try {
      return new URL(url).hostname.replace(/^www\./, '');
    } catch (e) {
      return '';
    }
  }

  function render(portals) {
    const grid = document.getElementById('grid');
    grid.innerHTML = '';
    portals.forEach((item, idx) => {
      const domain = getDomain(item.url);
      const iconUrl = domain ? `https://yandex.net{domain}?size=120` : '';
      const firstLetter = (item.title || 'W')[0].toUpperCase();

      const card = document.createElement('div');
      card.className = 'card';
      card.onclick = () => window.pywebview.api.open_portal(item.title, item.url);

      card.innerHTML = `
        <div class="card-top">
          <div class="favicon-wrap">
            ${iconUrl
              ? `<img src="${iconUrl}" onerror="this.outerHTML='<span class=fallback-letter>${firstLetter}</span>'">`
              : `<span class="fallback-letter">${firstLetter}</span>`
            }
          </div>
          <button class="del-btn" title="Удалить" onclick="event.stopPropagation(); delPortal(${idx})">✕</button>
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

  async function savePortal() {
    const title = document.getElementById('pName').value;
    const url = document.getElementById('pUrl').value;
    if (!title || !url) return;
    const updated = await window.pywebview.api.add_portal(title, url);
    document.getElementById('pName').value = '';
    document.getElementById('pUrl').value = '';
    closeModal();
    render(updated);
  }

  async function delPortal(idx) {
    const updated = await window.pywebview.api.delete_portal(idx);
    render(updated);
  }

  window.addEventListener('pywebviewready', async () => {
    const portals = await window.pywebview.api.get_portals();
    render(portals);
  });
</script>
</body>
</html>
"""

if __name__ == "__main__":
    api = HWLApi()
    window = webview.create_window(
        "HyperWork Lab (HWL)",
        html=HTML_UI,
        js_api=api,
        width=440,
        height=760,
        background_color="#0D1117"
    )
    api.window = window
    webview.start()
