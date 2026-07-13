from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📅 Записаться", callback_data="book")
    builder.button(text="🖼 Портфолио", callback_data="portfolio")
    builder.button(text="👤 Мой профиль", callback_data="profile")
    builder.button(text="📋 Мои записи", callback_data="my_appointments")
    builder.button(text="📞 Связаться с мастером", callback_data="contact")
    builder.adjust(1)
    return builder.as_markup()


def masters_kb(masters):
    builder = InlineKeyboardBuilder()
    for master in masters:
        builder.button(
            text=f"💅 {master['name']}",
            callback_data=f"master_{master['id']}"
        )
    builder.button(text="◀️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def services_kb(services):
    builder = InlineKeyboardBuilder()
    for service in services:
        builder.button(
            text=f"{service['name']} — {service['price']}₽ ({service['duration_minutes']} мин)",
            callback_data=f"service_{service['id']}"
        )
    builder.button(text="◀️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def nail_lengths_kb(lengths):
    builder = InlineKeyboardBuilder()
    for length in lengths:
        text = f"{length['name']}"
        if length['price_addition'] > 0:
            text += f" (+{length['price_addition']}₽)"
        builder.button(text=text, callback_data=f"length_{length['id']}")
    builder.button(text="◀️ Назад", callback_data="book")
    builder.adjust(1)
    return builder.as_markup()


def nail_shapes_kb(shapes):
    builder = InlineKeyboardBuilder()
    for shape in shapes:
        text = f"{shape['name']}"
        if shape['price_addition'] > 0:
            text += f" (+{shape['price_addition']}₽)"
        builder.button(text=text, callback_data=f"shape_{shape['id']}")
    builder.button(text="◀️ Назад", callback_data="book")
    builder.adjust(1)
    return builder.as_markup()


def dates_kb(dates):
    builder = InlineKeyboardBuilder()
    for d in dates:
        builder.button(text=d.strftime("%d.%m.%Y (%a)"), callback_data=f"date_{d.isoformat()}")
    builder.button(text="◀️ Назад", callback_data="book")
    builder.adjust(1)
    return builder.as_markup()


def times_kb(times, date_str):
    builder = InlineKeyboardBuilder()
    for t in times:
        builder.button(text=t, callback_data=f"time_{date_str}_{t}")
    builder.button(text="◀️ Назад", callback_data="book")
    builder.adjust(3)
    return builder.as_markup()


def confirm_booking_kb(date_str, time_str, service_id, length_id, shape_id):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="✅ Подтвердить",
        callback_data=f"confirm_{date_str}_{time_str}_{service_id}_{length_id}_{shape_id}"
    )
    builder.button(text="❌ Отмена", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def subscription_required_kb(channel: str = None):
    if not channel:
        channel = "@my_nail_master"
    channel = channel.lstrip("@")
    builder = InlineKeyboardBuilder()
    builder.button(text="📢 Подписаться на канал", url=f"https://t.me/{channel}")
    builder.button(text="✅ Проверить подписку", callback_data="check_subscription")
    builder.adjust(1)
    return builder.as_markup()


def design_upload_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="⏩ Пропустить", callback_data="skip_design")
    builder.button(text="✅ Готово", callback_data="finish_design")
    builder.adjust(2)
    return builder.as_markup()


def appointment_actions_kb(appointment_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отменить", callback_data=f"cancel_{appointment_id}")
    builder.button(text="◀️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def user_appointments_kb(appointments, now):
    from datetime import datetime
    builder = InlineKeyboardBuilder()

    for apt in appointments:
        apt_datetime = datetime.fromisoformat(f"{apt['date']} {apt['time']}")
        hours_until = (apt_datetime - now).total_seconds() / 3600

        if hours_until >= 24:
            builder.button(
                text=f"❌ Отменить {apt['date']} {apt['time']}",
                callback_data=f"cancel_{apt['id']}"
            )

    builder.button(text="◀️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()
