from apscheduler.schedulers.asyncio import AsyncIOScheduler

from database import (
    get_masters, get_upcoming_appointments, get_master_upcoming_appointments,
    mark_reminder_sent
)

scheduler = AsyncIOScheduler()


async def send_daily_reminders(bot):
    masters = await get_masters()

    for master in masters:
        master_id = master['id']

        # Notify clients
        appointments = await get_upcoming_appointments(master_id)
        for apt in appointments:
            try:
                await bot.send_message(
                    apt["telegram_id"],
                    f"Напоминание!\n\n"
                    f"Завтра у вас запись:\n"
                    f"{apt['service_name']}\n"
                    f"Дата: {apt['date']} в {apt['time']}\n\n"
                    f"Ждем вас!",
                )
                await mark_reminder_sent(apt["id"])
            except Exception as e:
                print(f"Ошибка отправки напоминания клиенту: {e}")

        # Notify master
        master_appointments = await get_master_upcoming_appointments(master_id)
        if master_appointments:
            master_info = await get_master_by_id(master_id)
            if master_info:
                text = "Завтрашние записи:\n\n"
                for apt in master_appointments:
                    text += (
                        f"{apt['time']} — {apt['user_name']}\n"
                        f"  {apt['service_name']}\n\n"
                    )
                try:
                    await bot.send_message(master_info['telegram_id'], text)
                except Exception as e:
                    print(f"Ошибка отправки напоминания мастеру: {e}")


async def get_master_by_id(master_id: int):
    from database import get_master_by_id as _get_master_by_id
    return await _get_master_by_id(master_id)


def setup_scheduler(bot):
    scheduler.add_job(send_daily_reminders, "cron", hour=10, minute=0, args=[bot])
    scheduler.start()
