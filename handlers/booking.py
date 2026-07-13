from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import date, timedelta, datetime

from states import Booking
from database import (
    get_master, get_master_by_id, get_masters,
    get_services, get_nail_lengths, get_nail_shapes, get_available_slots,
    get_available_dates,
    create_user, get_user, get_service, get_nail_length, get_nail_shape,
    create_appointment, get_user_appointments, cancel_appointment, add_design_photo,
    get_appointment_by_id
)
from keyboards.client_kb import (
    services_kb, nail_lengths_kb, nail_shapes_kb, dates_kb, times_kb,
    confirm_booking_kb, main_menu_kb, subscription_required_kb, design_upload_kb,
    user_appointments_kb, masters_kb
)

router = Router()


async def check_subscription(user_id: int, bot, channel_id: str) -> bool:
    try:
        member = await bot.get_chat_member(channel_id, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception as e:
        print(f"Subscription check failed: {e}")
        return True


async def get_master_id_from_state(state: FSMContext) -> int | None:
    data = await state.get_data()
    return data.get('master_id')


@router.callback_query(F.data == "book")
async def start_booking(callback: CallbackQuery, state: FSMContext, bot):
    masters = await get_masters()
    if not masters:
        await callback.message.edit_text(
            "К сожалению, мастера пока не добавлены.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "Выберите мастера:",
        reply_markup=masters_kb(masters)
    )
    await state.set_state(Booking.choosing_master)
    await callback.answer()


@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery, state: FSMContext, bot):
    data = await state.get_data()
    master_id = data.get('master_id')

    if master_id:
        master = await get_master_by_id(master_id)
        if master and master['channel_id']:
            if await check_subscription(callback.from_user.id, bot, master['channel_id']):
                services = await get_services(master_id)
                await callback.message.edit_text(
                    "Подписка подтверждена!\n\nВыберите услугу:",
                    reply_markup=services_kb(services)
                )
                await state.set_state(Booking.choosing_service)
            else:
                channel = master['channel_id'].lstrip("@")
                await callback.message.edit_text(
                    "Подписка не найдена.\n\nПожалуйста, подпишитесь на канал и попробуйте снова.",
                    reply_markup=subscription_required_kb(master['channel_id'])
                )
        else:
            services = await get_services(master_id)
            await callback.message.edit_text(
                "Выберите услугу:",
                reply_markup=services_kb(services)
            )
            await state.set_state(Booking.choosing_service)
    else:
        masters = await get_masters()
        await callback.message.edit_text(
            "Выберите мастера:",
            reply_markup=masters_kb(masters)
        )
        await state.set_state(Booking.choosing_master)
    await callback.answer()


@router.callback_query(F.data.startswith("master_"))
async def choose_master(callback: CallbackQuery, state: FSMContext, bot):
    master_id = int(callback.data.split("_")[1])
    await state.update_data(master_id=master_id)

    # Check subscription to this master's channel
    master = await get_master_by_id(master_id)
    if master and master['channel_id']:
        if not await check_subscription(callback.from_user.id, bot, master['channel_id']):
            channel = master['channel_id'].lstrip("@")
            await callback.message.edit_text(
                f"Для записи к этому мастеру необходимо подписаться на его канал!\n\n"
                f"Подпишитесь и нажмите кнопку ниже.",
                reply_markup=subscription_required_kb(channel)
            )
            await callback.answer()
            return

    services = await get_services(master_id)
    if not services:
        await callback.message.edit_text(
            "К сожалению, услуги пока не добавлены.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "Выберите услугу:",
        reply_markup=services_kb(services)
    )
    await state.set_state(Booking.choosing_service)
    await callback.answer()


@router.callback_query(F.data.startswith("service_"))
async def choose_service(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[1])
    await state.update_data(service_id=service_id)

    master_id = await get_master_id_from_state(state)
    lengths = await get_nail_lengths(master_id)
    if not lengths:
        await callback.message.edit_text(
            "Длины ногтей пока не добавлены. Свяжитесь с мастером.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "Выберите длину ногтей:",
        reply_markup=nail_lengths_kb(lengths)
    )
    await state.set_state(Booking.choosing_nail_length)
    await callback.answer()


@router.callback_query(F.data.startswith("length_"))
async def choose_nail_length(callback: CallbackQuery, state: FSMContext):
    length_id = int(callback.data.split("_")[1])
    await state.update_data(nail_length_id=length_id)

    master_id = await get_master_id_from_state(state)
    shapes = await get_nail_shapes(master_id)
    if not shapes:
        await callback.message.edit_text(
            "Формы ногтей пока не добавлены. Свяжитесь с мастером.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "Выберите форму ногтей:",
        reply_markup=nail_shapes_kb(shapes)
    )
    await state.set_state(Booking.choosing_nail_shape)
    await callback.answer()


@router.callback_query(F.data.startswith("shape_"))
async def choose_nail_shape(callback: CallbackQuery, state: FSMContext):
    shape_id = int(callback.data.split("_")[1])
    await state.update_data(nail_shape_id=shape_id)

    master_id = await get_master_id_from_state(state)
    available_dates = await get_available_dates(master_id)

    if not available_dates:
        await callback.message.edit_text(
            "К сожалению, мастер пока не добавил расписание.\n"
            "Попробуйте позже или свяжитесь с мастером.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    dates = [date.fromisoformat(d) for d in available_dates]

    await callback.message.edit_text(
        "Выберите дату:",
        reply_markup=dates_kb(dates)
    )
    await state.set_state(Booking.choosing_date)
    await callback.answer()


@router.callback_query(F.data.startswith("date_"))
async def choose_date(callback: CallbackQuery, state: FSMContext):
    date_str = callback.data.split("_", 1)[1]
    await state.update_data(date_str=date_str)

    data = await state.get_data()
    master_id = data["master_id"]
    slots = await get_available_slots(master_id, date_str, data["service_id"])

    if not slots:
        await callback.message.edit_text(
            "На эту дату нет свободных слотов.\nВыберите другую дату.",
            reply_markup=dates_kb([date.fromisoformat(date_str) + timedelta(days=i) for i in range(1, 15)])
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "Выберите время:",
        reply_markup=times_kb(slots, date_str)
    )
    await state.set_state(Booking.choosing_time)
    await callback.answer()


@router.callback_query(F.data.startswith("time_"))
async def choose_time(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    date_str = parts[1]
    time_str = parts[2]
    await state.update_data(time_str=time_str)

    await callback.message.edit_text(
        "Введите ваш телефон для связи:"
    )
    await state.set_state(Booking.waiting_phone)
    await callback.answer()


@router.message(Booking.waiting_phone)
async def process_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    if len(phone) < 10 or not phone.replace("+", "").isdigit():
        await message.answer("Пожалуйста, введите корректный номер телефона:")
        return

    await state.update_data(phone=phone)
    await state.update_data(photos=[])

    await message.answer(
        "Прикрепите фото желаемого дизайна (до 3 фото).\n"
        "Или нажмите 'Пропустить' чтобы продолжить без фото.",
        reply_markup=design_upload_kb()
    )
    await state.set_state(Booking.uploading_design)


@router.message(Booking.uploading_design, F.photo)
async def upload_design_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data.get("photos", [])

    if len(photos) >= 3:
        await message.answer("Максимум 3 фото. Нажмите 'Готово' чтобы продолжить.")
        return

    file_id = message.photo[-1].file_id
    photos.append(file_id)
    await state.update_data(photos=photos)

    remaining = 3 - len(photos)
    if remaining > 0:
        await message.answer(
            f"Фото {len(photos)}/3 сохранено.\n"
            f"Можно прикрепить ещё {remaining} фото или нажать 'Готово'.",
            reply_markup=design_upload_kb()
        )
    else:
        await message.answer("Все 3 фото загружены. Нажмите 'Готово'.", reply_markup=design_upload_kb())


@router.callback_query(F.data == "skip_design")
async def skip_design(callback: CallbackQuery, state: FSMContext):
    await show_confirmation(callback, state)


@router.callback_query(F.data == "finish_design")
async def finish_design(callback: CallbackQuery, state: FSMContext):
    await show_confirmation(callback, state)


async def show_confirmation(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    master_id = data['master_id']
    service = await get_service(data["service_id"])
    length = await get_nail_length(data["nail_length_id"])
    shape = await get_nail_shape(data["nail_shape_id"])
    photos = data.get("photos", [])

    total_price = service['price'] + length['price_addition'] + shape['price_addition']

    text = (
        f"Подтвердите запись:\n\n"
        f"Услуга: {service['name']} ({service['price']}₽)\n"
        f"Длина: {length['name']} (+{length['price_addition']}₽)\n"
        f"Форма: {shape['name']} (+{shape['price_addition']}₽)\n"
        f"Дата: {data['date_str']}\n"
        f"Время: {data['time_str']}\n"
        f"Телефон: {data['phone']}\n"
        f"Фото дизайна: {len(photos)} шт.\n"
        f"Итого: {total_price}₽"
    )

    await callback.message.edit_text(
        text,
        reply_markup=confirm_booking_kb(
            data['date_str'], data['time_str'],
            data['service_id'], data['nail_length_id'], data['nail_shape_id']
        )
    )
    await state.set_state(Booking.confirming)
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_"))
async def confirm_booking(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    date_str = parts[1]
    time_str = parts[2]
    service_id = int(parts[3])
    length_id = int(parts[4])
    shape_id = int(parts[5])

    data = await state.get_data()
    master_id = data['master_id']

    # Create or get user
    user = await get_user(master_id, callback.from_user.id)
    if not user:
        await create_user(master_id, callback.from_user.id, callback.from_user.full_name)
        user = await get_user(master_id, callback.from_user.id)

    appointment_id = await create_appointment(
        master_id, user["id"], service_id, length_id, shape_id,
        date_str, time_str, data["phone"]
    )

    photos = data.get("photos", [])
    for file_id in photos:
        await add_design_photo(appointment_id, file_id)

    service = await get_service(service_id)
    length = await get_nail_length(length_id)
    shape = await get_nail_shape(shape_id)
    total_price = service['price'] + length['price_addition'] + shape['price_addition']

    await callback.message.edit_text(
        "Запись подтверждена!\n\n"
        f"Услуга: {service['name']}\n"
        f"Длина: {length['name']}\n"
        f"Форма: {shape['name']}\n"
        f"Дата: {date_str}\n"
        f"Время: {time_str}\n"
        f"Итого: {total_price}₽\n\n"
        "Напоминание придет за день до процедуры.",
        reply_markup=main_menu_kb()
    )
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "my_appointments")
async def show_appointments(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    master_id = data.get('master_id')

    if not master_id:
        await callback.message.edit_text(
            "Сначала выберите мастера для просмотра записей.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    appointments = await get_user_appointments(master_id, callback.from_user.id)

    if not appointments:
        await callback.message.edit_text(
            "У вас пока нет записей.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    now = datetime.now()

    text = "Ваши записи:\n\n"
    for apt in appointments:
        total = apt['service_price'] + apt['length_price'] + apt['shape_price']
        apt_datetime = datetime.fromisoformat(f"{apt['date']} {apt['time']}")
        hours_until = (apt_datetime - now).total_seconds() / 3600

        status = ""
        if hours_until < 0:
            status = " (завершена)"
        elif hours_until < 24:
            status = " (менее 24ч — отмена невозможна)"

        text += (
            f"{apt['service_name']}\n"
            f"  Длина: {apt['length_name']}\n"
            f"  Форма: {apt['shape_name']}\n"
            f"  Дата: {apt['date']} в {apt['time']}{status}\n"
            f"  Цена: {total}₽\n\n"
        )

    await callback.message.edit_text(text, reply_markup=user_appointments_kb(appointments, now))
    await callback.answer()


@router.callback_query(F.data.startswith("cancel_"))
async def cancel_booking(callback: CallbackQuery, state: FSMContext):
    appointment_id = int(callback.data.split("_")[1])

    apt = await get_appointment_by_id(appointment_id)

    if not apt:
        await callback.answer("Запись не найдена", show_alert=True)
        return

    apt_datetime = datetime.fromisoformat(f"{apt['date']} {apt['time']}")
    hours_until = (apt_datetime - datetime.now()).total_seconds() / 3600

    if hours_until < 24:
        await callback.answer("Отмена невозможна менее чем за 24 часа до процедуры", show_alert=True)
        return

    await cancel_appointment(appointment_id)

    await callback.message.edit_text(
        "Запись отменена.",
        reply_markup=main_menu_kb()
    )
    await callback.answer()
