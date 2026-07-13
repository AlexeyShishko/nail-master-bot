from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import date, timedelta

from config import MASTER_PASSWORD
from states import MasterAuth, AdminService, AdminNailLength, AdminNailShape, AdminSchedule, AdminPortfolio
from database import (
    get_master, verify_master, register_master, update_master_channel,
    get_services, add_service, update_service, delete_service, get_service,
    get_nail_lengths, add_nail_length, update_nail_length, delete_nail_length, get_nail_length,
    get_nail_shapes, add_nail_shape, update_nail_shape, delete_nail_shape, get_nail_shape,
    add_schedule, get_schedule, get_today_appointments, get_monthly_stats, get_monthly_total,
    get_monthly_appointments, get_appointment_photos,
    add_portfolio_photo, get_portfolio_photos, delete_portfolio_photo
)
from keyboards.admin_kb import (
    admin_menu_kb, admin_services_kb, admin_service_edit_kb,
    admin_nail_lengths_kb, admin_nail_length_edit_kb,
    admin_nail_shapes_kb, admin_nail_shape_edit_kb,
    admin_schedule_kb, admin_stats_month_kb,
    admin_portfolio_kb, admin_portfolio_upload_kb, admin_portfolio_delete_kb,
    admin_appointments_kb
)
from keyboards.client_kb import main_menu_kb

router = Router()


async def get_master_id(user_id: int) -> int | None:
    master = await get_master(user_id)
    return master['id'] if master else None


@router.message(F.text == "/admin")
async def cmd_admin(message: Message, state: FSMContext):
    master = await get_master(message.from_user.id)

    if not master:
        await message.answer(
            "Для входа в панель мастера необходима регистрация.\n\n"
            "Как вас зовут?"
        )
        await state.set_state(MasterAuth.waiting_name)
        return

    await state.update_data(master_id=master['id'])
    await message.answer(
        f"С возвращением, {master['name']}!\n\nВведите пароль для входа:"
    )
    await state.set_state(MasterAuth.logging_in)


@router.message(MasterAuth.waiting_name)
async def master_register_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 50:
        await message.answer("Пожалуйста, введите корректное имя (от 2 до 50 символов)")
        return

    await state.update_data(name=name)
    await message.answer("Введите пароль мастера:")
    await state.set_state(MasterAuth.waiting_password)


@router.message(MasterAuth.waiting_password)
async def master_register_password(message: Message, state: FSMContext):
    password = message.text.strip()

    if password != MASTER_PASSWORD:
        await message.answer("Неверный пароль. Попробуйте снова:")
        return

    data = await state.get_data()
    await register_master(message.from_user.id, data['name'], password)

    master = await get_master(message.from_user.id)
    await state.update_data(master_id=master['id'])

    await message.answer(
        "Отлично! Теперь привяжите ваш Telegram-канал.\n\n"
        "Введите username канала (например, @my_salon):\n"
        "Это нужно для проверки подписки клиентов."
    )
    await state.set_state(MasterAuth.waiting_channel)


@router.message(MasterAuth.waiting_channel)
async def master_register_channel(message: Message, state: FSMContext):
    channel = message.text.strip()

    if not channel.startswith("@"):
        await message.answer("Канал должен начинаться с @ (например, @my_salon):")
        return

    if len(channel) < 5:
        await message.answer("Введите корректный username канала:")
        return

    data = await state.get_data()
    master_id = data.get('master_id')

    if not master_id:
        await message.answer("Ошибка. Начните заново: /admin")
        await state.clear()
        return

    await update_master_channel(master_id, channel)
    await state.clear()

    await message.answer(
        f"Канал {channel} привязан!\n\n"
        "Теперь клиенты будут проверять подписку на ваш канал.\n"
        "Не забудьте добавить бота администратором канала.",
        reply_markup=admin_menu_kb()
    )


@router.message(MasterAuth.logging_in)
async def master_login(message: Message, state: FSMContext):
    password = message.text.strip()
    data = await state.get_data()
    master_id = data.get('master_id')

    if not master_id:
        await message.answer("Ошибка. Начните заново: /admin")
        await state.clear()
        return

    master = await verify_master(message.from_user.id, password)

    if not master:
        await message.answer("Неверный пароль. Попробуйте снова:")
        return

    await state.update_data(master_id=master['id'])
    await state.clear()

    await message.answer(
        f"Вход выполнен!\n\nЧем могу помочь?",
        reply_markup=admin_menu_kb()
    )


@router.callback_query(F.data == "admin")
async def admin_menu(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text(
        "Админ-панель\n\nВыберите действие:",
        reply_markup=admin_menu_kb()
    )
    await callback.answer()


@router.message(F.text == "/channel")
async def cmd_change_channel(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        await message.answer("Сначала войдите в панель мастера: /admin")
        return

    master = await get_master_by_id(master_id)
    current_channel = master['channel_id'] if master and master['channel_id'] else "не привязан"

    await message.answer(
        f"Текущий канал: {current_channel}\n\n"
        "Введите новый username канала (например, @my_salon):"
    )
    await state.update_data(master_id=master_id)
    await state.set_state(MasterAuth.waiting_channel)


@router.callback_query(F.data == "admin_today")
async def admin_today(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    appointments = await get_today_appointments(master_id)

    if not appointments:
        await callback.message.edit_text(
            "На сегодня записей нет.",
            reply_markup=admin_menu_kb()
        )
        await callback.answer()
        return

    text = "Записи на сегодня:\n\n"
    for apt in appointments:
        text += (
            f"{apt['time']} — {apt['user_name']}\n"
            f"  {apt['service_name']} ({apt['price']}₽)\n\n"
        )

    await callback.message.edit_text(text, reply_markup=admin_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "admin_monthly_appointments")
async def admin_monthly_appointments(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    today = date.today()
    appointments = await get_monthly_appointments(master_id, today.year, today.month)

    if not appointments:
        await callback.message.edit_text(
            "В этом месяце записей нет.",
            reply_markup=admin_menu_kb()
        )
        await callback.answer()
        return

    month_names = {
        1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
        5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
        9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
    }

    text = f"Записи за {month_names[today.month]} {today.year}:\n\n"
    for apt in appointments:
        total = apt['service_price'] + apt['length_price'] + apt['shape_price']
        text += (
            f"ID: {apt['id']}\n"
            f"{apt['date']} {apt['time']}\n"
            f"  {apt['user_name']} ({apt['phone']})\n"
            f"  {apt['service_name']} / {apt['length_name']} / {apt['shape_name']}\n"
            f"  {total}₽\n\n"
        )

    text += f"Всего: {len(appointments)} записей\nНажмите кнопку чтобы посмотреть фото:"

    await callback.message.edit_text(text, reply_markup=admin_appointments_kb(appointments))
    await callback.answer()


@router.callback_query(F.data.startswith("admin_photos_"))
async def admin_view_photos(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    appointment_id = int(callback.data.split("_")[2])
    photos = await get_appointment_photos(appointment_id)

    if not photos:
        await callback.answer("Фото не прикреплены", show_alert=True)
        return

    await callback.answer(f"Отправляю {len(photos)} фото...")

    for photo in photos:
        await callback.message.answer_photo(photo['file_id'])


# --- Services ---

@router.callback_query(F.data == "admin_services")
async def admin_services(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    services = await get_services(master_id)
    await callback.message.edit_text(
        "Управление услугами:",
        reply_markup=admin_services_kb(services)
    )
    await callback.answer()


@router.callback_query(F.data == "admin_add_service")
async def admin_add_service(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text("Введите название услуги:")
    await state.set_state(AdminService.waiting_name)
    await callback.answer()


@router.message(AdminService.waiting_name)
async def admin_service_name(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    await state.update_data(name=message.text.strip())
    await message.answer("Введите длительность в минутах:")
    await state.set_state(AdminService.waiting_duration)


@router.message(AdminService.waiting_duration)
async def admin_service_duration(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    try:
        duration = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return

    await state.update_data(duration=duration)
    await message.answer("Введите цену в рублях:")
    await state.set_state(AdminService.waiting_price)


@router.message(AdminService.waiting_price)
async def admin_service_price(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    try:
        price = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return

    data = await state.get_data()
    await add_service(data["master_id"], data["name"], data["duration"], price)
    await state.clear()

    services = await get_services(data["master_id"])
    await message.answer(
        "Услуга добавлена!",
        reply_markup=admin_services_kb(services)
    )


@router.callback_query(F.data.startswith("admin_edit_"))
async def admin_edit_service(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    service_id = int(callback.data.split("_")[2])
    service = await get_service(service_id)

    await callback.message.edit_text(
        f"{service['name']}\n\n"
        f"Длительность: {service['duration_minutes']} мин\n"
        f"Цена: {service['price']}₽",
        reply_markup=admin_service_edit_kb(service_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_delete_service_"))
async def admin_delete_service(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    service_id = int(callback.data.split("_")[3])
    await delete_service(service_id)

    services = await get_services(master_id)
    await callback.message.edit_text(
        "Услуга удалена.",
        reply_markup=admin_services_kb(services)
    )
    await callback.answer()


# --- Nail Lengths ---

@router.callback_query(F.data == "admin_nail_lengths")
async def admin_nail_lengths(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    lengths = await get_nail_lengths(master_id)
    await callback.message.edit_text(
        "Управление длинами ногтей:",
        reply_markup=admin_nail_lengths_kb(lengths)
    )
    await callback.answer()


@router.callback_query(F.data == "admin_add_nail_length")
async def admin_add_nail_length(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text("Введите название длины (например, 'Короткие'):")
    await state.set_state(AdminNailLength.waiting_name)
    await callback.answer()


@router.message(AdminNailLength.waiting_name)
async def admin_nail_length_name(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    await state.update_data(name=message.text.strip())
    await message.answer("Введите наценку в рублях (0 если без наценки):")
    await state.set_state(AdminNailLength.waiting_price)


@router.message(AdminNailLength.waiting_price)
async def admin_nail_length_price(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    try:
        price = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return

    data = await state.get_data()
    await add_nail_length(data["master_id"], data["name"], price)
    await state.clear()

    lengths = await get_nail_lengths(data["master_id"])
    await message.answer(
        "Длина добавлена!",
        reply_markup=admin_nail_lengths_kb(lengths)
    )


@router.callback_query(F.data.startswith("admin_edit_length_"))
async def admin_edit_nail_length(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    length_id = int(callback.data.split("_")[3])
    length = await get_nail_length(length_id)

    await callback.message.edit_text(
        f"{length['name']}\n\nНаценка: +{length['price_addition']}₽",
        reply_markup=admin_nail_length_edit_kb(length_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_delete_nail_length_"))
async def admin_delete_nail_length(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    length_id = int(callback.data.split("_")[4])
    await delete_nail_length(length_id)

    lengths = await get_nail_lengths(master_id)
    await callback.message.edit_text(
        "Длина удалена.",
        reply_markup=admin_nail_lengths_kb(lengths)
    )
    await callback.answer()


# --- Nail Shapes ---

@router.callback_query(F.data == "admin_nail_shapes")
async def admin_nail_shapes(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    shapes = await get_nail_shapes(master_id)
    await callback.message.edit_text(
        "Управление формами ногтей:",
        reply_markup=admin_nail_shapes_kb(shapes)
    )
    await callback.answer()


@router.callback_query(F.data == "admin_add_nail_shape")
async def admin_add_nail_shape(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text("Введите название формы (например, 'Миндалевидная'):")
    await state.set_state(AdminNailShape.waiting_name)
    await callback.answer()


@router.message(AdminNailShape.waiting_name)
async def admin_nail_shape_name(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    await state.update_data(name=message.text.strip())
    await message.answer("Введите наценку в рублях (0 если без наценки):")
    await state.set_state(AdminNailShape.waiting_price)


@router.message(AdminNailShape.waiting_price)
async def admin_nail_shape_price(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    try:
        price = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return

    data = await state.get_data()
    await add_nail_shape(data["master_id"], data["name"], price)
    await state.clear()

    shapes = await get_nail_shapes(data["master_id"])
    await message.answer(
        "Форма добавлена!",
        reply_markup=admin_nail_shapes_kb(shapes)
    )


@router.callback_query(F.data.startswith("admin_edit_shape_"))
async def admin_edit_nail_shape(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    shape_id = int(callback.data.split("_")[3])
    shape = await get_nail_shape(shape_id)

    await callback.message.edit_text(
        f"{shape['name']}\n\nНаценка: +{shape['price_addition']}₽",
        reply_markup=admin_nail_shape_edit_kb(shape_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_delete_nail_shape_"))
async def admin_delete_nail_shape(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    shape_id = int(callback.data.split("_")[4])
    await delete_nail_shape(shape_id)

    shapes = await get_nail_shapes(master_id)
    await callback.message.edit_text(
        "Форма удалена.",
        reply_markup=admin_nail_shapes_kb(shapes)
    )
    await callback.answer()


# --- Schedule ---

@router.callback_query(F.data == "admin_schedule")
async def admin_schedule(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.message.edit_text(
        "Управление расписанием:",
        reply_markup=admin_schedule_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_add_schedule")
async def admin_add_schedule(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text(
        "Введите дату в формате YYYY-MM-DD (например, 2026-07-15):"
    )
    await state.set_state(AdminSchedule.waiting_date)
    await callback.answer()


@router.message(AdminSchedule.waiting_date)
async def admin_schedule_date(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    date_str = message.text.strip()
    try:
        date.fromisoformat(date_str)
    except ValueError:
        await message.answer("Неверный формат даты. Используйте YYYY-MM-DD:")
        return

    await state.update_data(date_str=date_str)
    await message.answer("Введите начало рабочего времени (например, 09:00):")
    await state.set_state(AdminSchedule.waiting_start_time)


@router.message(AdminSchedule.waiting_start_time)
async def admin_schedule_start(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    time_str = message.text.strip()
    if len(time_str) != 5 or time_str[2] != ":":
        await message.answer("Неверный формат. Используйте ЧЧ:ММ (например, 09:00):")
        return

    await state.update_data(start_time=time_str)
    await message.answer("Введите конец рабочего времени (например, 20:00):")
    await state.set_state(AdminSchedule.waiting_end_time)


@router.message(AdminSchedule.waiting_end_time)
async def admin_schedule_end(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    time_str = message.text.strip()
    if len(time_str) != 5 or time_str[2] != ":":
        await message.answer("Неверный формат. Используйте ЧЧ:ММ (например, 20:00):")
        return

    data = await state.get_data()
    await add_schedule(data["master_id"], data["date_str"], data["start_time"], time_str)
    await state.clear()

    await message.answer(
        "Расписание добавлено!",
        reply_markup=admin_menu_kb()
    )


@router.callback_query(F.data == "admin_view_schedule")
async def admin_view_schedule(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    today = date.today()
    text = "Расписание на ближайшие 7 дней:\n\n"

    for i in range(7):
        d = today + timedelta(days=i)
        slots = await get_schedule(master_id, d.isoformat())
        if slots:
            text += f"{d.isoformat()}:\n"
            for slot in slots:
                text += f"  {slot['start_time']} - {slot['end_time']}\n"
            text += "\n"

    if text == "Расписание на ближайшие 7 дней:\n\n":
        text += "Расписание не заполнено."

    await callback.message.edit_text(text, reply_markup=admin_menu_kb())
    await callback.answer()


# --- Monthly Stats ---

@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.message.edit_text(
        "Выберите месяц для статистики:",
        reply_markup=admin_stats_month_kb()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_stats_"))
async def admin_stats_month(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    parts = callback.data.split("_")
    year = int(parts[2])
    month = int(parts[3])

    month_names = {
        1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
        5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
        9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
    }

    stats = await get_monthly_stats(master_id, year, month)
    total = await get_monthly_total(master_id, year, month)

    if not stats or not total or not total['client_count']:
        await callback.message.edit_text(
            f"Статистика за {month_names[month]} {year}:\n\nЗаписей нет.",
            reply_markup=admin_stats_month_kb()
        )
        await callback.answer()
        return

    text = f"Статистика за {month_names[month]} {year}:\n\n"
    for stat in stats:
        text += f"{stat['name']}: {stat['count']} записей, {stat['total']}₽\n"

    text += (
        f"\nВсего клиентов: {total['client_count']}\n"
        f"Общий доход: {total['total']}₽"
    )

    await callback.message.edit_text(text, reply_markup=admin_stats_month_kb())
    await callback.answer()


# --- Portfolio ---

@router.callback_query(F.data == "admin_portfolio")
async def admin_portfolio(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.message.edit_text(
        "Управление портфолио:",
        reply_markup=admin_portfolio_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_portfolio_add")
async def admin_portfolio_add(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.update_data(master_id=master_id)
    await callback.message.edit_text(
        "Отправьте фото для портфолио.\n"
        "Можно отправить несколько фото подряд.\n"
        "Нажмите 'Готово' когда закончите.",
        reply_markup=admin_portfolio_upload_kb()
    )
    await state.set_state(AdminPortfolio.uploading_photo)
    await callback.answer()


@router.message(AdminPortfolio.uploading_photo, F.photo)
async def admin_portfolio_upload(message: Message, state: FSMContext):
    master_id = await get_master_id(message.from_user.id)
    if not master_id:
        return

    file_id = message.photo[-1].file_id
    caption = message.caption if message.caption else None
    await add_portfolio_photo(master_id, file_id, caption)

    await message.answer(
        "Фото добавлено в портфолио!\n"
        "Отправьте ещё фото или нажмите 'Готово'.",
        reply_markup=admin_portfolio_upload_kb()
    )


@router.callback_query(F.data == "admin_portfolio_done")
async def admin_portfolio_done(callback: CallbackQuery, state: FSMContext):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.clear()
    await callback.message.edit_text(
        "Портфолио обновлено!",
        reply_markup=admin_portfolio_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_portfolio_view")
async def admin_portfolio_view(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    photos = await get_portfolio_photos(master_id)

    if not photos:
        await callback.answer("Портфолио пусто", show_alert=True)
        return

    await callback.answer(f"Отправляю {len(photos)} фото...")

    for photo in photos:
        await callback.message.answer_photo(
            photo['file_id'],
            caption=photo['caption']
        )


@router.callback_query(F.data == "admin_portfolio_delete")
async def admin_portfolio_delete(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    photos = await get_portfolio_photos(master_id)

    if not photos:
        await callback.answer("Портфолио пусто", show_alert=True)
        return

    await callback.message.edit_text(
        "Выберите фото для удаления:",
        reply_markup=admin_portfolio_delete_kb(photos)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_portfolio_del_"))
async def admin_portfolio_delete_photo(callback: CallbackQuery):
    master_id = await get_master_id(callback.from_user.id)
    if not master_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    photo_id = int(callback.data.split("_")[3])
    await delete_portfolio_photo(photo_id)

    photos = await get_portfolio_photos(master_id)
    if photos:
        await callback.message.edit_text(
            "Фото удалено. Выберите ещё:",
            reply_markup=admin_portfolio_delete_kb(photos)
        )
    else:
        await callback.message.edit_text(
            "Портфолио пусто.",
            reply_markup=admin_portfolio_kb()
        )
    await callback.answer()
