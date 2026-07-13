from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Записи на сегодня", callback_data="admin_today")
    builder.button(text="📋 Записи за месяц", callback_data="admin_monthly_appointments")
    builder.button(text="📅 Расписание", callback_data="admin_schedule")
    builder.button(text="💅 Услуги", callback_data="admin_services")
    builder.button(text="📏 Длины ногтей", callback_data="admin_nail_lengths")
    builder.button(text="💎 Формы ногтей", callback_data="admin_nail_shapes")
    builder.button(text="🖼 Портфолио", callback_data="admin_portfolio")
    builder.button(text="📈 Статистика за месяц", callback_data="admin_stats")
    builder.button(text="◀️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def admin_services_kb(services):
    builder = InlineKeyboardBuilder()
    for service in services:
        builder.button(
            text=f"{service['name']} — {service['price']}₽",
            callback_data=f"admin_edit_{service['id']}"
        )
    builder.button(text="➕ Добавить услугу", callback_data="admin_add_service")
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_service_edit_kb(service_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Редактировать", callback_data=f"admin_edit_service_{service_id}")
    builder.button(text="🗑 Удалить", callback_data=f"admin_delete_service_{service_id}")
    builder.button(text="◀️ Назад", callback_data="admin_services")
    builder.adjust(1)
    return builder.as_markup()


def admin_nail_lengths_kb(lengths):
    builder = InlineKeyboardBuilder()
    for length in lengths:
        builder.button(
            text=f"{length['name']} — +{length['price_addition']}₽",
            callback_data=f"admin_edit_length_{length['id']}"
        )
    builder.button(text="➕ Добавить длину", callback_data="admin_add_nail_length")
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_nail_length_edit_kb(length_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Редактировать", callback_data=f"admin_edit_length_{length_id}")
    builder.button(text="🗑 Удалить", callback_data=f"admin_delete_nail_length_{length_id}")
    builder.button(text="◀️ Назад", callback_data="admin_nail_lengths")
    builder.adjust(1)
    return builder.as_markup()


def admin_nail_shapes_kb(shapes):
    builder = InlineKeyboardBuilder()
    for shape in shapes:
        builder.button(
            text=f"{shape['name']} — +{shape['price_addition']}₽",
            callback_data=f"admin_edit_shape_{shape['id']}"
        )
    builder.button(text="➕ Добавить форму", callback_data="admin_add_nail_shape")
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_nail_shape_edit_kb(shape_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Редактировать", callback_data=f"admin_edit_shape_{shape_id}")
    builder.button(text="🗑 Удалить", callback_data=f"admin_delete_nail_shape_{shape_id}")
    builder.button(text="◀️ Назад", callback_data="admin_nail_shapes")
    builder.adjust(1)
    return builder.as_markup()


def admin_schedule_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить рабочий день", callback_data="admin_add_schedule")
    builder.button(text="📋 Текущее расписание", callback_data="admin_view_schedule")
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_stats_month_kb():
    builder = InlineKeyboardBuilder()
    from datetime import date
    today = date.today()
    for i in range(3):
        m = today.month - i
        y = today.year
        if m <= 0:
            m += 12
            y -= 1
        month_names = {
            1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
            5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
            9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
        }
        builder.button(
            text=f"{month_names[m]} {y}",
            callback_data=f"admin_stats_{y}_{m}"
        )
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_appointments_kb(appointments):
    builder = InlineKeyboardBuilder()
    for apt in appointments:
        builder.button(
            text=f"📸 {apt['user_name']} {apt['date']}",
            callback_data=f"admin_photos_{apt['id']}"
        )
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_portfolio_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Загрузить фото", callback_data="admin_portfolio_add")
    builder.button(text="🖼 Смотреть портфолио", callback_data="admin_portfolio_view")
    builder.button(text="🗑 Удалить фото", callback_data="admin_portfolio_delete")
    builder.button(text="◀️ Назад", callback_data="admin")
    builder.adjust(1)
    return builder.as_markup()


def admin_portfolio_upload_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Готово", callback_data="admin_portfolio_done")
    builder.button(text="◀️ Назад", callback_data="admin_portfolio")
    builder.adjust(1)
    return builder.as_markup()


def admin_portfolio_delete_kb(photos):
    builder = InlineKeyboardBuilder()
    for photo in photos:
        caption = photo['caption'] if photo['caption'] else f"Фото {photo['id']}"
        builder.button(
            text=f"🗑 {caption[:20]}",
            callback_data=f"admin_portfolio_del_{photo['id']}"
        )
    builder.button(text="◀️ Назад", callback_data="admin_portfolio")
    builder.adjust(1)
    return builder.as_markup()
