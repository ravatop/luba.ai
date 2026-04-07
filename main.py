"""
Люба — AI Ассистент для Windows
Дипломный проект
"""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config import Config
from core.logger import setup_logger
from core.assistant import LyubaAssistant

def main():
    config = Config.load()
    setup_logger(
        log_file=config.get("logging","file") or "data/logs/lyuba.log",
        level=config.get("logging","level") or "INFO",
        debug=config.get("logging","debug_mode") or False,
    )
    assistant = LyubaAssistant(config)

    # Запуск Telegram бота если включён
    if config.get("telegram","enabled"):
        from modules.net.telegram_bot import TelegramBot
        bot = TelegramBot(config, assistant)
        bot.start()

    # GUI или CLI
    if config.get("gui","enabled") if config.get("gui","enabled") is not None else True:
        from gui.main_window import LyubaGUI
        app = LyubaGUI(assistant)
        app.run()
    else:
        asyncio.run(assistant.run_cli())

if __name__ == "__main__":
    main()
