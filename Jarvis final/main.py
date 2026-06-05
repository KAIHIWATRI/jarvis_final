from __future__ import annotations

import argparse
import asyncio
import signal
import threading
from loguru import logger

from core.integration_manager import JarvisCore
from core.startup import StartupManager
from ui.dashboard import JarvisUI
from utils.logger import setup_logger


def run_async_core(core: JarvisCore) -> None:
    async def runner() -> None:
        await core.start()
        while not core.threads.shutdown_event.is_set():
            await asyncio.sleep(0.25)

    try:
        asyncio.run(runner())
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")


def run_with_ui(background: bool = False) -> None:
    setup_logger()
    ui = JarvisUI()
    core = JarvisCore(ui=ui, background=background)
    ui.bind_core(core)

    if background:
        ui.withdraw()

    core_thread = threading.Thread(target=run_async_core, args=(core,), name="jarvis-async-core", daemon=True)
    core_thread.start()

    logger.info("JARVIS UI loop started")
    ui.mainloop()
    core.request_shutdown()


def run_headless(background: bool = True) -> None:
    setup_logger()
    core = JarvisCore(ui=None, background=background)
    run_async_core(core)


def main() -> None:
    parser = argparse.ArgumentParser(description="JARVIS AI Assistant")
    parser.add_argument("--background", action="store_true", help="Start hidden/background mode")
    parser.add_argument("--headless", action="store_true", help="Run without UI")
    parser.add_argument("--install-startup", action="store_true", help="Start JARVIS automatically with Windows")
    parser.add_argument("--remove-startup", action="store_true", help="Remove Windows startup launcher")
    args = parser.parse_args()

    if args.install_startup:
        setup_logger()
        path = StartupManager().install()
        print(f"Installed Windows startup launcher: {path}")
        return

    if args.remove_startup:
        setup_logger()
        StartupManager().remove()
        print("Removed Windows startup launcher.")
        return

    if args.headless:
        run_headless(background=True)
    else:
        run_with_ui(background=args.background)


if __name__ == "__main__":
    main()
