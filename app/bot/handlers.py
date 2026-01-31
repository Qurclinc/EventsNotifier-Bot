import asyncio

from aiogram import Router, F, types
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import app.keyboards as kb
from bots import db
from app.dt_worker import Date
import datetime
from config import MAX_LENGTH

router = Router()
dt = Date()

class Add(StatesGroup):
    date = State()
    time = State()
    name = State()
    has_started = State()

# РАБОТА С РАСПИСАНИЕМ
async def checker(chat_id):
    while True:
        await dt.check_date(chat_id)
        await asyncio.sleep(60)


@router.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    try:
        flag = (await state.get_data())["has_started"]
    except Exception:
        flag = False
    if flag is False:
        # РАБОТА С РАСПИСАНИЕМ
        asyncio.create_task(checker(message.from_user.id))
        table_name = f"u{str(message.from_user.id)}"
        await db.create_db(table_name)
        await state.set_state(Add.has_started)
        await state.update_data(has_started=True)
        await message.answer("Добро пожаловать! Я ваш бот-ежедневник. Всегда готов помочь вам организовать ваш день и не пропустить важные события. Просто дайте мне знать, о чем нужно напомнить, и я позабочусь обо всем остальном. Давайте начнем!\n\nДля этого используйте панель настроек <i>/settings</i>\nВ случае если остались вопросы - команда <i>/help</i> поможет!", parse_mode="html")
    else:
        await message.answer("Вы уже начали.")

@router.message(Command("help"))
async def help(message: types.Message):
    await message.answer("Бот, который может напоминать о важных вещах и событиях самой разной перспективы. Начиная от приёма таблеток, заканчивая ежегодным напоминанием о дне рождения.\n Является совмещением ежедневника и напоминалки. То есть, можно задать напоминание на определенную дату и время, и каждый год в указанное число и время будет приходить напоминане о событии. Для их добавления необходимо вызвать панель настроек <i>/settings</i> с помощью соответственной команды.\nКаждому пользователю отводится 25 событий одновременно. Автоматического удаление <b>не</b> происходит.\n\nВ случае обнаружения ошибки свяжитесь с создателем <i>/report</i>", parse_mode="html")

@router.message(Command("report"))
async def report(message: types.Message):
    await message.answer("<a href=\"t.me/user0635\">Связаться с создателем</a>", parse_mode="html")

# @router.message(F.text == "Настройки ⚙️")
@router.message(Command("settings"))
async def settings(message: types.Message):
    await message.answer("Панель настроек", reply_markup=kb.settings_kb)

@router.callback_query(F.data == "add")
async def add_event(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer("")
    if len((await db.get_data("u" + str(callback.message.chat.id)))) == MAX_LENGTH:
        await callback.message.answer("Извините, но вы уже создали максимальное количество событий.")
    else:
        await callback.message.answer("Отлично! Напишите дату в формате дд.мм")
        await state.set_state(Add.date)

@router.message(Add.date)
async def set_date(message: types.Message, state: FSMContext):
    try:
        line = list(map(int, message.text.split(".")))
        line = datetime.datetime(year=2000, month=line[1], day=line[0])
        await message.answer("Хорошо. Теперь время события в формате чч:мм")
        await state.update_data(date=line.strftime("%d.%m"))
        await state.set_state(Add.time)
    except Exception:
        await message.answer("Неверная дата! Вводите дату в формате дд.мм и убедитесь, что она валидна!")
        await state.set_state(Add.date)

@router.message(Add.time)
async def set_time(message: types.Message, state: FSMContext):
    try:
        line = list(map(int, message.text.split(":")))
        line = datetime.time(hour=line[0], minute=line[1])
        await message.answer("Хорошо. Теперь введите подпись события.")
        await state.update_data(time=line.strftime("%H:%M"))
        await state.set_state(Add.name)
    except Exception:
        await message.answer("Неверное время! Вводите время в формате чч:мм и убедитесь, что оно валидна!")
        await state.set_state(Add.time)


@router.message(Add.name)
async def set_name(message: types.Message, state: FSMContext):
    try:
        if message.content_type != types.ContentType.TEXT:
            raise TypeError
        await message.answer("Событие успешно добавлено!", reply_markup=kb.settings_kb)
        await state.update_data(name=message.text)
        data = await state.get_data()
        await db.add_row("u" + str(message.from_user.id), data["date"], data["time"], data["name"])
        await state.clear()
        await state.set_state(Add.has_started)
        await state.update_data(has_started=True)
    except TypeError:
        await message.answer("Неверный ввод! Подпись должна быть текстом!")
        await state.set_state(Add.name)

@router.callback_query(F.data == "show")
async def show_events(callback: types.CallbackQuery):
    await callback.answer("")
    await callback.message.edit_text("Ваши события:", reply_markup=await kb.events("u" + str(callback.message.chat.id), "do_" + callback.data))

@router.callback_query(F.data == "remove")
async def show_events(callback: types.CallbackQuery):
    await callback.answer("")
    await callback.message.edit_text("Какое событие удалить?", reply_markup=await kb.events("u" + str(callback.message.chat.id), "do_" + callback.data))

@router.callback_query(F.data.startswith("do"))
async def do_something(callback: types.CallbackQuery):
    await callback.answer("")
    c_data = callback.data.split("_")
    data = list(map(str, (await db.get_data("u" + str(callback.message.chat.id), int(c_data[2])))[0]))
    if c_data[1] == "show":
        await callback.message.answer("\n".join(data[1:]))
    if c_data[1] == "remove":
        try:
            await db.delete_row("u" + str(callback.message.chat.id), data[0])
            await callback.message.edit_text("Событие удалено!", reply_markup=await kb.events("u" + str(callback.message.chat.id), "do_remove"))
        except Exception:
            await callback.message.edit_text("Не удалось удалить событие.")

@router.callback_query(F.data == "back")
async def go_back(callback: types.CallbackQuery):
    await callback.message.edit_text("Меню настроек", reply_markup=kb.settings_kb)

@router.callback_query(F.data == "close")
async def close_pannel(callback: types.CallbackQuery):
    await callback.answer("")
    await callback.message.edit_text("Панель закрыта.")