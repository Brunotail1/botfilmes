import logging
import asyncio
from typing import Callable, Coroutine, Any
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

def start_scheduler(coro_func: Callable[[], Coroutine[Any, Any, None]], loop: asyncio.AbstractEventLoop) -> None:
    """
    Inicia o agendador para rodar a função corotina todos os dias às 12:00.
    """
    scheduler = AsyncIOScheduler(event_loop=loop)
    
    import zoneinfo
    # Configura o gatilho para disparar todo dia à meia-noite (00:00) no fuso de SP
    fuso = zoneinfo.ZoneInfo("America/Sao_Paulo")
    trigger = CronTrigger(hour=0, minute=0, timezone=fuso)
    
    scheduler.add_job(
        coro_func,
        trigger=trigger,
        id="daily_movie",
        name="Enviar filme diário",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Agendador iniciado! O filme diário será enviado todos os dias à meia-noite (00:00).")
