"""Decision Engine — мозг Любы. Разбирает команду и направляет в нужный модуль."""
import re, json
from core.logger import get_logger
from core.events import bus

log = get_logger("lyuba.decision")

INTENT_PATTERNS = [
    ("open_app",      [r"открой (.+)", r"запусти (.+)", r"открыть (.+)"]),
    ("close_app",     [r"закрой (.+)", r"закрыть (.+)"]),
    ("create_file",   [r"создай файл (.+)", r"создать файл (.+)"]),
    ("delete_file",   [r"удали файл (.+)", r"удалить файл (.+)"]),
    ("read_file",     [r"прочитай файл (.+)", r"что в файле (.+)"]),
    ("screenshot",    [r"сделай скриншот", r"скриншот экрана"]),
    ("search_web",    [r"найди в интернете (.+)", r"поищи (.+)", r"погугли (.+)"]),
    ("open_url",      [r"открой сайт (.+)", r"перейди на (.+)"]),
    ("create_excel",  [r"создай таблицу (.+)", r"создай excel (.+)", r"сделай таблицу (.+)"]),
    ("create_pptx",   [r"создай презентацию (.+)", r"сделай презентацию (.+)"]),
    ("create_docx",   [r"создай документ (.+)", r"напиши документ (.+)"]),
    ("run_code",      [r"выполни код(.+)?", r"запусти код(.+)?"]),
    ("sys_info",      [r"покажи систему", r"статус системы", r"сколько памяти", r"загрузка процессора"]),
    ("send_notify",   [r"уведоми (.+)", r"напомни (.+)"]),
    ("set_mode",      [r"режим (.+)", r"переключи режим (.+)"]),
    ("list_plugins",  [r"покажи плагины", r"список плагинов"]),
    ("history",       [r"история действий", r"что ты делала"]),
]

class DecisionEngine:
    def __init__(self, assistant, config):
        self.assistant = assistant
        self.config = config

    def _detect_intent(self, text: str):
        t = text.lower().strip()
        for intent, patterns in INTENT_PATTERNS:
            for p in patterns:
                m = re.search(p, t)
                if m:
                    groups = m.groups()
                    arg = groups[0].strip() if groups and groups[0] else ""
                    return intent, arg
        return "ai_chat", text

    async def process(self, text: str) -> str:
        intent, arg = self._detect_intent(text)
        log.info(f"Intent: {intent} | arg: {arg}")
        await bus.emit_async("intent_detected", intent=intent, arg=arg, text=text)

        a = self.assistant
        try:
            if intent == "open_app":
                return a.get("apps").open(arg)
            elif intent == "close_app":
                return a.get("apps").close(arg)
            elif intent == "create_file":
                return a.get("files").create(arg)
            elif intent == "delete_file":
                return a.get("files").delete(arg)
            elif intent == "read_file":
                return a.get("files").read(arg)
            elif intent == "screenshot":
                path = a.get("vision").screenshot()
                return f"Скриншот сохранён: {path}"
            elif intent == "search_web":
                return await a.get("internet").search(arg)
            elif intent == "open_url":
                a.get("browser").open_url(arg)
                return f"Открываю: {arg}"
            elif intent == "create_excel":
                return a.get("office").create_excel(arg)
            elif intent == "create_pptx":
                return a.get("office").create_pptx(arg)
            elif intent == "create_docx":
                return a.get("office").create_docx(arg)
            elif intent == "run_code":
                return a.get("code").execute(arg)
            elif intent == "sys_info":
                return a.get("monitor").get_status()
            elif intent == "send_notify":
                a.get("notify").send(arg)
                return f"Уведомление отправлено: {arg}"
            elif intent == "set_mode":
                return self._set_mode(arg)
            elif intent == "list_plugins":
                return a.get("plugins").list_plugins()
            elif intent == "history":
                return a.get("history").get_recent(10)
            else:
                return await self._ai_chat(text)
        except Exception as e:
            log.error(f"Decision error [{intent}]: {e}")
            return f"Ошибка при выполнении: {e}"

    def _set_mode(self, mode: str) -> str:
        modes = ["assistant", "silent", "auto"]
        mode = mode.strip().lower()
        if mode in modes:
            self.config.set(mode, "modes", "current")
            return f"Режим переключён на: {mode}"
        return f"Неизвестный режим. Доступны: {', '.join(modes)}"

    async def _ai_chat(self, text: str) -> str:
        """Отправка в LLM если не распознан локальный intent."""
        memory = self.assistant.get("memory")
        memory.add_message("user", text)
        messages = memory.get_context()

        provider = self.config.get("ai", "provider")
        try:
            if provider == "anthropic":
                import anthropic
                client = anthropic.Anthropic(api_key=self.config.get("ai", "api_key"))
                resp = client.messages.create(
                    model=self.config.get("ai", "model") or "claude-opus-4-20250514",
                    max_tokens=self.config.get("ai", "max_tokens") or 1024,
                    system=self.config.get("ai", "system_prompt"),
                    messages=messages,
                )
                answer = resp.content[0].text
            elif provider == "openai":
                import openai
                openai.api_key = self.config.get("ai", "api_key")
                resp = openai.chat.completions.create(
                    model=self.config.get("ai", "model") or "gpt-4",
                    messages=[{"role": "system", "content": self.config.get("ai", "system_prompt")}] + messages,
                    max_tokens=self.config.get("ai", "max_tokens") or 1024,
                )
                answer = resp.choices[0].message.content
            else:
                answer = "API не настроен. Укажи api_key в settings.json"
        except Exception as e:
            log.error(f"AI API error: {e}")
            answer = f"Ошибка подключения к AI: {e}"

        memory.add_message("assistant", answer)
        return answer
