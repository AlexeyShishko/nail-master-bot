from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from states import Registration
from database import get_user, create_user, get_portfolio_photos, get_masters
from keyboards.client_kb import main_menu_kb, masters_kb

router = Router()


@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Добро пожаловать!\n\nЯ помогу вам записаться на маникюр.",
        reply_markup=main_menu_kb()
    )


@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Чем могу помочь?",
        reply_markup=main_menu_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    master_id = data.get('master_id')

    if not master_id:
        await callback.message.edit_text(
            "Сначала выберите мастера для просмотра профиля.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    user = await get_user(master_id, callback.from_user.id)
    if user:
        await callback.message.edit_text(
            f"Ваш профиль\n\n"
            f"Имя: {user['name']}\n"
            f"Telegram ID: {user['telegram_id']}\n"
            f"Зарегистрирован: {user['created_at'][:10]}",
            reply_markup=main_menu_kb()
        )
    else:
        await callback.message.edit_text(
            "Вы ещё не записывались ни к одному мастеру.\n"
            "Нажмите 'Записаться' чтобы начать.",
            reply_markup=main_menu_kb()
        )
    await callback.answer()


@router.callback_query(F.data == "contact")
async def contact_master(callback: CallbackQuery):
    from config import CHANNEL_ID
    await callback.message.edit_text(
        f"Связаться с мастером\n\n"
        f"Канал: {CHANNEL_ID}\n"
        "Или напишите нам в личные сообщения.",
        reply_markup=main_menu_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "portfolio")
async def show_portfolio(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    master_id = data.get('master_id')

    if not master_id:
        masters = await get_masters()
        if not masters:
            await callback.message.edit_text(
                "Мастера пока не добавлены.",
                reply_markup=main_menu_kb()
            )
            await callback.answer()
            return

        await callback.message.edit_text(
            "Выберите мастера для просмотра портфолио:",
            reply_markup=masters_kb(masters)
        )
        await callback.answer()
        return

    photos = await get_portfolio_photos(master_id)

    if not photos:
        await callback.message.edit_text(
            "Портфолио пока пусто.",
            reply_markup=main_menu_kb()
        )
        await callback.answer()
        return

    await callback.answer(f"Отправляю {len(photos)} фото...")

    for photo in photos:
        await callback.message.answer_photo(
            photo['file_id'],
            caption=photo['caption']
        )
