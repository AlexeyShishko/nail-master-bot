from aiogram.fsm.state import State, StatesGroup


class MasterAuth(StatesGroup):
    waiting_name = State()
    waiting_password = State()
    waiting_channel = State()
    logging_in = State()


class Registration(StatesGroup):
    waiting_name = State()


class Booking(StatesGroup):
    choosing_master = State()
    choosing_service = State()
    choosing_nail_length = State()
    choosing_nail_shape = State()
    choosing_date = State()
    choosing_time = State()
    waiting_phone = State()
    uploading_design = State()
    confirming = State()


class AdminService(StatesGroup):
    waiting_name = State()
    waiting_duration = State()
    waiting_price = State()


class AdminNailLength(StatesGroup):
    waiting_name = State()
    waiting_price = State()


class AdminNailShape(StatesGroup):
    waiting_name = State()
    waiting_price = State()


class AdminSchedule(StatesGroup):
    waiting_date = State()
    waiting_start_time = State()
    waiting_end_time = State()


class AdminPortfolio(StatesGroup):
    uploading_photo = State()
    waiting_caption = State()
