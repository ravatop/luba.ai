# Люба — AI Ассистент для Windows

Дипломный проект. Полнофункциональный AI ассистент для Windows с голосовым управлением, управлением файлами, браузером, офисными документами и многим другим.

## Быстрый старт

```
1. Установи Python 3.10+
2. Запусти install.bat
3. Открой settings.json — вставь API ключ
4. Запусти start.bat
```

## Структура проекта

```
lyuba/
├── main.py                  # Точка входа
├── settings.json            # Конфигурация
├── requirements.txt
├── install.bat
├── start.bat
├── build_exe.bat
├── core/
│   ├── assistant.py         # Главный класс
│   ├── config.py            # Конфигурация
│   ├── decision_engine.py   # AI мозг
│   ├── events.py            # Event bus
│   ├── logger.py            # Логирование
│   └── security.py          # Безопасность
├── modules/
│   ├── voice/
│   │   ├── stt.py           # Распознавание речи
│   │   ├── tts.py           # Синтез речи
│   │   └── emotion_detector.py
│   ├── system/
│   │   ├── file_manager.py  # Файлы
│   │   ├── app_manager.py   # Приложения
│   │   ├── screen_vision.py # OCR + скриншоты
│   │   └── sys_monitor.py   # CPU/RAM
│   ├── data/
│   │   ├── office_manager.py # Excel/PPTX/DOCX
│   │   └── knowledge_base.py
│   ├── net/
│   │   ├── browser_manager.py
│   │   ├── internet.py
│   │   ├── email_manager.py
│   │   └── telegram_bot.py
│   ├── ext/
│   │   ├── plugin_manager.py
│   │   ├── code_executor.py
│   │   └── image_gen.py
│   ├── ux/
│   │   ├── notification.py
│   │   └── calendar_manager.py
│   └── infra/
│       ├── memory_manager.py
│       ├── cache.py
│       ├── scheduler.py
│       └── action_history.py
├── gui/
│   └── main_window.py       # GUI Tkinter
├── plugins/                 # Папка для плагинов
└── data/                    # Данные, логи, база
```

## Настройка API

Открой `settings.json`:
```json
{
  "ai": {
    "provider": "anthropic",
    "api_key": "sk-ant-...",
    "model": "claude-opus-4-20250514"
  }
}
```

## Голосовые команды

| Команда | Действие |
|---|---|
| "люба, открой браузер" | Открыть Chrome |
| "найди в интернете ..." | Поиск DuckDuckGo |
| "создай таблицу продажи" | Excel файл |
| "сделай скриншот" | Скриншот экрана |
| "покажи систему" | CPU/RAM статус |
| "создай файл test.txt" | Новый файл |
| "история действий" | Последние команды |

## Сборка .exe

```
build_exe.bat
```

## Добавление плагина

Создай файл `plugins/my_plugin.py`:
```python
class Plugin:
    name = "Мой плагин"
    
    def run(self, *args, **kwargs):
        return "Плагин работает!"
```
