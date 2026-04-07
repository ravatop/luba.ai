"""Главный класс ассистента — связывает все модули вместе."""
import asyncio
from core.config import Config
from core.logger import setup_logger, get_logger
from core.events import bus
from core import security

log = get_logger("lyuba.assistant")

class LyubaAssistant:
    def __init__(self, config: Config):
        self.config = config
        self.name = config.get("assistant", "name") or "Люба"
        self._modules = {}
        self._running = False
        self._setup_logger()
        self._load_modules()
        log.info(f"{self.name} инициализирована")

    def _setup_logger(self):
        setup_logger(
            log_file=self.config.get("logging", "file") or "data/logs/lyuba.log",
            level=self.config.get("logging", "level") or "INFO",
            debug=self.config.get("logging", "debug_mode") or False,
        )

    def _load_modules(self):
        from modules.infra.memory_manager import MemoryManager
        from modules.infra.scheduler import TaskScheduler
        from modules.infra.cache import CacheManager
        from modules.voice.tts import TTS
        from modules.voice.stt import STT
        from modules.system.file_manager import FileManager
        from modules.system.app_manager import AppManager
        from modules.system.screen_vision import ScreenVision
        from modules.system.sys_monitor import SysMonitor
        from modules.data.office_manager import OfficeManager
        from modules.data.knowledge_base import KnowledgeBase
        from modules.net.browser_manager import BrowserManager
        from modules.net.internet import InternetModule
        from modules.ext.plugin_manager import PluginManager
        from modules.ext.code_executor import CodeExecutor
        from modules.ux.notification import NotificationManager
        from modules.infra.action_history import ActionHistory
        from core.decision_engine import DecisionEngine

        self._modules["memory"]       = MemoryManager(self.config)
        self._modules["scheduler"]    = TaskScheduler(self.config)
        self._modules["cache"]        = CacheManager(self.config)
        self._modules["tts"]          = TTS(self.config)
        self._modules["stt"]          = STT(self.config)
        self._modules["files"]        = FileManager(self.config)
        self._modules["apps"]         = AppManager(self.config)
        self._modules["vision"]       = ScreenVision(self.config)
        self._modules["monitor"]      = SysMonitor(self.config)
        self._modules["office"]       = OfficeManager(self.config)
        self._modules["knowledge"]    = KnowledgeBase(self.config)
        self._modules["browser"]      = BrowserManager(self.config)
        self._modules["internet"]     = InternetModule(self.config)
        self._modules["plugins"]      = PluginManager(self.config)
        self._modules["code"]         = CodeExecutor(self.config)
        self._modules["notify"]       = NotificationManager(self.config)
        self._modules["history"]      = ActionHistory(self.config)
        self._modules["decision"]     = DecisionEngine(self, self.config)

        log.info(f"Загружено модулей: {len(self._modules)}")

    def get(self, module: str):
        return self._modules.get(module)

    async def process_text(self, text: str, source: str = "text") -> str:
        """Основной метод обработки любого ввода."""
        log.info(f"[{source}] Ввод: {text}")
        self.get("history").add("input", text, source=source)

        # Кэш
        cached = self.get("cache").get(text)
        if cached:
            log.info("Ответ из кэша")
            return cached

        # Решение — что делать
        response = await self.get("decision").process(text)

        self.get("cache").set(text, response)
        self.get("history").add("output", response, source=source)
        await bus.emit_async("response_ready", text=response, source=source)
        return response

    async def speak(self, text: str):
        self.get("tts").speak(text)

    async def listen_once(self) -> str:
        return self.get("stt").listen_once()

    async def run_cli(self):
        """Текстовый режим без GUI."""
        self._running = True
        print(f"\n{'='*50}\n  {self.name} запущена. Введите 'выход' для выхода.\n{'='*50}\n")
        while self._running:
            try:
                user_input = input("Вы: ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ("выход", "exit", "quit"):
                    break
                response = await self.process_text(user_input)
                print(f"\n{self.name}: {response}\n")
            except KeyboardInterrupt:
                break
        print("Люба завершила работу.")

    def stop(self):
        self._running = False
        self.get("scheduler").stop()
        log.info("Люба остановлена")
