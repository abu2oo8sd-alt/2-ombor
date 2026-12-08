import os
import asyncio
import logging
import hashlib
import hmac
import json
import time
import uuid
import mimetypes
import tempfile
from pathlib import Path
from aiohttp import web
from aiogram import Bot, Dispatcher, F, BaseMiddleware
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message, Update, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton,
    ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton,
    WebAppInfo, MenuButtonWebApp
)
from supabase import create_client

# =========================================================
# CONFIG — Render Environment Variables
# =========================================================
TOKEN = os.getenv("BOT_TOKEN")
BASE_URL = (os.getenv("RENDER_EXTERNAL_URL") or "").rstrip("/")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
SUPABASE_URL = (os.getenv("SUPABASE_URL") or "").rstrip("/")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

SUPER_ADMIN_ID = 5000535277
CHANNEL_ID = -1002328943187  # Loyihalar fayllari yuboriladigan kanal
REQUIRED_CHANNEL = "@producto8"  # Majburiy obuna kanali
REQUIRED_CHANNEL_URL = "https://t.me/producto8"
WEBHOOK_PATH = "/telegram-webhook"
MINI_APP_DIR = Path(__file__).parent / "mini_app"

required = {
    "BOT_TOKEN": TOKEN,
    "RENDER_EXTERNAL_URL": BASE_URL,
    "WEBHOOK_SECRET": WEBHOOK_SECRET,
    "SUPABASE_URL": SUPABASE_URL,
    "SUPABASE_SECRET_KEY": SUPABASE_SECRET_KEY,
}
for key, value in required.items():
    if not value:
        raise ValueError(f"{key} Render Environment ichida topilmadi!")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("autocad-projects-bot")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())
supabase = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)

# =========================================================
# LANGUAGES AND TRANSLATIONS
# =========================================================
LANGUAGES = {
    "uz": "🇺🇿 O‘zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}

T = {
    "uz": {
        "welcome": "👋 AutoCAD Projects botiga xush kelibsiz!\nTilni tanlang:",
        "sub_title": "🔒 Botdan foydalanish uchun avval kanalimizga a’zo bo‘ling.",
        "sub_join": "📢 Kanalga a’zo bo‘lish",
        "sub_check": "✅ A’zolikni tekshirish",
        "sub_required": "❌ Siz hali kanalga a’zo emassiz. Avval a’zo bo‘ling, so‘ng tekshiring.",
        "sub_ok": "✅ A’zolik tasdiqlandi! Endi botdan foydalanishingiz mumkin.",
        "sub_error": "⚠️ A’zolikni tekshirib bo‘lmadi. Birozdan keyin qayta urinib ko‘ring.",
        "language_saved": "✅ Til saqlandi.",
        "choose_language": "🌐 Tilni tanlang:",
        "choose_category": "📂 Kerakli loyiha kategoriyasini tanlang:",
        "search": "🔎 Loyiha qidirish",
        "contact": "📞 Aloqa",
        "settings": "⚙️ Til sozlamalari",
        "back": "🔙 Bosh menyu",
        "admin_menu": "⚙️ Admin boshqaruv paneli",
        "add_project": "➕ Loyiha qo‘shish",
        "delete_project": "🗑 Loyihani o‘chirish",
        "projects": "📁 Loyihalar",
        "admins": "👥 Adminlar",
        "admin_add": "➕ Admin qo‘shish",
        "admin_remove": "➖ Admin chiqarish",
        "enter_title": "📝 Loyiha nomini yuboring:",
        "enter_category": "📂 Loyiha kategoriyasini tanlang:",
        "enter_description": "📄 Loyiha tavsifini yuboring yoki «O‘tkazish»ni bosing:",
        "skip": "⏭ O‘tkazish",
        "send_file": "📎 Endi loyiha faylini Telegram hujjati (Document) sifatida yuboring:",
        "saved": "✅ Loyiha kanalga va bazaga saqlandi!",
        "save_error": "❌ Saqlashda xatolik yuz berdi. Render Logs'ni tekshiring.",
        "invalid_file": "❗ Iltimos, faylni Document sifatida yuboring.",
        "invalid_category": "❗ Ro‘yxatdan kategoriyani tanlang.",
        "enter_project_id": "🆔 O‘chiriladigan loyiha ID raqamini yuboring:",
        "deleted": "✅ Loyiha o‘chirildi.",
        "project_missing": "❌ Bunday ID bilan loyiha topilmadi.",
        "delete_error": "❌ Loyihani o‘chirishda xatolik yuz berdi.",
        "enter_admin_id": "Yangi adminning Telegram ID raqamini yuboring:",
        "enter_remove_admin_id": "Chiqariladigan adminning Telegram ID raqamini yuboring:",
        "admin_added": "✅ Admin qo‘shildi.",
        "admin_removed": "✅ Admin chiqarildi.",
        "admin_exists": "Bu foydalanuvchi allaqachon admin.",
        "admin_missing": "Bunday admin topilmadi.",
        "bad_id": "❗ ID faqat raqamlardan iborat bo‘lishi kerak.",
        "admin_only": "⛔ Bu bo‘lim faqat adminlar uchun.",
        "super_only": "⛔ Adminlarni faqat asosiy admin boshqarishi mumkin.",
        "no_projects": "Hozircha loyihalar mavjud emas.",
        "projects_title": "📁 Loyihalar ro‘yxati:",
        "search_prompt": "🔎 Qidiriladigan loyiha nomini yozing:",
        "searching": "🔎 Qidirilmoqda...",
        "search_results": "🔎 Qidiruv natijalari:",
        "not_found": "😕 Loyiha topilmadi.",
        "contact_prompt": "✍️ Adminga yubormoqchi bo‘lgan xabaringizni yozing:",
        "contact_sent": "✅ Xabaringiz adminga yuborildi.",
        "contact_failed": "❌ Xabar yuborilmadi. Keyinroq urinib ko‘ring.",
        "cancel": "❌ Bekor qilish",
        "cancelled": "❌ Amal bekor qilindi.",
        "reply_help": "Javob formati: /reply TELEGRAM_ID xabar",
        "reply_sent": "✅ Javob yuborildi.",
        "reply_failed": "❌ Javob yuborilmadi.",
        "user_message": "📩 Foydalanuvchidan xabar\nID: {id}\nIsm: {name}\n\n{text}",
        "error": "❌ Xatolik yuz berdi. Keyinroq urinib ko‘ring.",
    },
    "ru": {
        "welcome": "👋 Добро пожаловать в AutoCAD Projects!\nВыберите язык:",
        "sub_title": "🔒 Чтобы пользоваться ботом, сначала подпишитесь на наш канал.",
        "sub_join": "📢 Подписаться на канал",
        "sub_check": "✅ Проверить подписку",
        "sub_required": "❌ Вы ещё не подписались на канал. Подпишитесь и проверьте снова.",
        "sub_ok": "✅ Подписка подтверждена! Теперь вы можете пользоваться ботом.",
        "sub_error": "⚠️ Не удалось проверить подписку. Попробуйте немного позже.",
        "language_saved": "✅ Язык сохранён.",
        "choose_language": "🌐 Выберите язык:",
        "choose_category": "📂 Выберите категорию проекта:",
        "search": "🔎 Поиск проектов",
        "contact": "📞 Связаться с администратором",
        "settings": "⚙️ Настройки языка",
        "back": "🔙 Главное меню",
        "admin_menu": "⚙️ Панель администратора",
        "add_project": "➕ Добавить проект",
        "delete_project": "🗑 Удалить проект",
        "projects": "📁 Проекты",
        "admins": "👥 Администраторы",
        "admin_add": "➕ Добавить администратора",
        "admin_remove": "➖ Удалить администратора",
        "enter_title": "📝 Отправьте название проекта:",
        "enter_category": "📂 Выберите категорию проекта:",
        "enter_description": "📄 Отправьте описание или нажмите «Пропустить»:",
        "skip": "⏭ Пропустить",
        "send_file": "📎 Теперь отправьте файл проекта как документ Telegram:",
        "saved": "✅ Проект сохранён в канале и базе данных!",
        "save_error": "❌ Ошибка сохранения. Проверьте Render Logs.",
        "invalid_file": "❗ Отправьте файл как документ (Document).",
        "invalid_category": "❗ Выберите категорию из списка.",
        "enter_project_id": "🆔 Отправьте ID проекта для удаления:",
        "deleted": "✅ Проект удалён.",
        "project_missing": "❌ Проект с таким ID не найден.",
        "delete_error": "❌ Ошибка при удалении проекта.",
        "enter_admin_id": "Отправьте Telegram ID нового администратора:",
        "enter_remove_admin_id": "Отправьте Telegram ID администратора для удаления:",
        "admin_added": "✅ Администратор добавлен.",
        "admin_removed": "✅ Администратор удалён.",
        "admin_exists": "Этот пользователь уже является администратором.",
        "admin_missing": "Администратор не найден.",
        "bad_id": "❗ ID должен содержать только цифры.",
        "admin_only": "⛔ Этот раздел доступен только администраторам.",
        "super_only": "⛔ Управлять администраторами может только главный администратор.",
        "no_projects": "Пока проектов нет.",
        "projects_title": "📁 Список проектов:",
        "search_prompt": "🔎 Введите название проекта для поиска:",
        "searching": "🔎 Идёт поиск...",
        "search_results": "🔎 Результаты поиска:",
        "not_found": "😕 Проект не найден.",
        "contact_prompt": "✍️ Напишите сообщение администратору:",
        "contact_sent": "✅ Сообщение отправлено администратору.",
        "contact_failed": "❌ Не удалось отправить сообщение. Попробуйте позже.",
        "cancel": "❌ Отмена",
        "cancelled": "❌ Действие отменено.",
        "reply_help": "Формат ответа: /reply TELEGRAM_ID текст",
        "reply_sent": "✅ Ответ отправлен.",
        "reply_failed": "❌ Не удалось отправить ответ.",
        "user_message": "📩 Сообщение от пользователя\nID: {id}\nИмя: {name}\n\n{text}",
        "error": "❌ Произошла ошибка. Попробуйте позже.",
    },
    "en": {
        "welcome": "👋 Welcome to AutoCAD Projects!\nChoose your language:",
        "sub_title": "🔒 Please subscribe to our channel before using the bot.",
        "sub_join": "📢 Subscribe to the channel",
        "sub_check": "✅ Check subscription",
        "sub_required": "❌ You have not joined the channel yet. Join it and check again.",
        "sub_ok": "✅ Subscription confirmed! You can now use the bot.",
        "sub_error": "⚠️ Could not verify your subscription. Please try again later.",
        "language_saved": "✅ Language saved.",
        "choose_language": "🌐 Choose your language:",
        "choose_category": "📂 Choose a project category:",
        "search": "🔎 Search projects",
        "contact": "📞 Contact admin",
        "settings": "⚙️ Language settings",
        "back": "🔙 Main menu",
        "admin_menu": "⚙️ Admin panel",
        "add_project": "➕ Add project",
        "delete_project": "🗑 Delete project",
        "projects": "📁 Projects",
        "admins": "👥 Administrators",
        "admin_add": "➕ Add administrator",
        "admin_remove": "➖ Remove administrator",
        "enter_title": "📝 Send the project title:",
        "enter_category": "📂 Choose the project category:",
        "enter_description": "📄 Send a description or press Skip:",
        "skip": "⏭ Skip",
        "send_file": "📎 Now send the project file as a Telegram document:",
        "saved": "✅ Project saved to the channel and database!",
        "save_error": "❌ Save error. Check Render Logs.",
        "invalid_file": "❗ Please send the file as a Telegram Document.",
        "invalid_category": "❗ Choose a category from the list.",
        "enter_project_id": "🆔 Send the project ID to delete:",
        "deleted": "✅ Project deleted.",
        "project_missing": "❌ No project found with that ID.",
        "delete_error": "❌ Error while deleting the project.",
        "enter_admin_id": "Send the Telegram ID of the new administrator:",
        "enter_remove_admin_id": "Send the Telegram ID of the administrator to remove:",
        "admin_added": "✅ Administrator added.",
        "admin_removed": "✅ Administrator removed.",
        "admin_exists": "This user is already an administrator.",
        "admin_missing": "Administrator not found.",
        "bad_id": "❗ ID must contain digits only.",
        "admin_only": "⛔ This section is for administrators only.",
        "super_only": "⛔ Only the main administrator can manage administrators.",
        "no_projects": "There are no projects yet.",
        "projects_title": "📁 Project list:",
        "search_prompt": "🔎 Enter a project name to search:",
        "searching": "🔎 Searching...",
        "search_results": "🔎 Search results:",
        "not_found": "😕 Project not found.",
        "contact_prompt": "✍️ Write your message to the administrator:",
        "contact_sent": "✅ Your message has been sent to the administrator.",
        "contact_failed": "❌ Message could not be sent. Please try again later.",
        "cancel": "❌ Cancel",
        "cancelled": "❌ Action cancelled.",
        "reply_help": "Reply format: /reply TELEGRAM_ID message",
        "reply_sent": "✅ Reply sent.",
        "reply_failed": "❌ Could not send the reply.",
        "user_message": "📩 Message from user\nID: {id}\nName: {name}\n\n{text}",
        "error": "❌ An error occurred. Please try again later.",
    },
}

# Categories intentionally exclude: Factory, Objects, Water/sewer,
# Ready DWG blocks, Ready details, Fonts and linetypes.
CATEGORIES = [
    "🏠 Uy",
    "🏢 Ofis",
    "🛋 Interyer dizayn",
    "🏫 Maktab va bog‘cha",
    "🛍 Savdo markazi",
    "🛣 Yo‘l va ko‘prik",
    "🏗 Boshqa binolar",
    "☕ Kichik kafelar",
    "🚏 Aqlli bekatlar",
    "🚗 Avtomobillar",
    "⚡ Elektr chizmalari",
    "🧱 Konstruksiya va fundament",
    "🪑 Mebel chizmalari",
    "🌳 Landshaft dizayn",
    "📐 Tayyor shablonlar",
    "🎨 Hatch va teksturalar",
    "🚜 Ferma va chorvachilik loyihalari",
]

CATEGORY_TRANSLATIONS = {
    "uz": CATEGORIES,
    "ru": [
        "🏠 Дом", "🏢 Офис", "🛋 Дизайн интерьера", "🏫 Школа и детский сад",
        "🛍 Торговый центр", "🛣 Дороги и мосты", "🏗 Другие здания",
        "☕ Небольшие кафе", "🚏 Умные остановки", "🚗 Автомобили",
        "⚡ Электрические схемы", "🧱 Конструкции и фундамент",
        "🪑 Чертежи мебели", "🌳 Ландшафтный дизайн", "📐 Готовые шаблоны",
        "🎨 Штриховки и текстуры", "🚜 Фермы и животноводство",
    ],
    "en": [
        "🏠 House", "🏢 Office", "🛋 Interior design", "🏫 School and kindergarten",
        "🛍 Shopping mall", "🛣 Roads and bridges", "🏗 Other buildings",
        "☕ Small cafes", "🚏 Smart bus stops", "🚗 Vehicles",
        "⚡ Electrical drawings", "🧱 Structures and foundations",
        "🪑 Furniture drawings", "🌳 Landscape design", "📐 Ready templates",
        "🎨 Hatches and textures", "🚜 Farm and livestock projects",
    ],
}
CATEGORY_TO_CANONICAL = {
    CATEGORY_TRANSLATIONS[lang][i]: CATEGORIES[i]
    for lang in LANGUAGES for i in range(len(CATEGORIES))
}

# Compact category navigation; canonical database values stay unchanged.
CATEGORY_GROUPS = {
    "🏠 Bino va inshootlar": ["🏠 Uy", "🏢 Ofis", "🏫 Maktab va bog‘cha", "🛍 Savdo markazi", "🏗 Boshqa binolar", "☕ Kichik kafelar"],
    "🛋 Interyer va mebel": ["🛋 Interyer dizayn", "🪑 Mebel chizmalari"],
    "🛣 Infratuzilma": ["🛣 Yo‘l va ko‘prik", "🚏 Aqlli bekatlar", "⚡ Elektr chizmalari"],
    "🧱 Konstruksiya": ["🧱 Konstruksiya va fundament"],
    "🌳 Landshaft va maxsus": ["🌳 Landshaft dizayn", "🚗 Avtomobillar", "🚜 Ferma va chorvachilik loyihalari"],
    "📐 Tayyor materiallar": ["📐 Tayyor shablonlar", "🎨 Hatch va teksturalar"],
}
CATEGORY_GROUP_TRANSLATIONS = {
    "uz": list(CATEGORY_GROUPS.keys()),
    "ru": ["🏠 Здания и сооружения", "🛋 Интерьер и мебель", "🛣 Инфраструктура", "🧱 Конструкции", "🌳 Ландшафт и спецпроекты", "📐 Готовые материалы"],
    "en": ["🏠 Buildings", "🛋 Interior and furniture", "🛣 Infrastructure", "🧱 Structures", "🌳 Landscape and special", "📐 Ready materials"],
}
CATEGORY_GROUP_TO_KEY = {
    CATEGORY_GROUP_TRANSLATIONS[lang][i]: list(CATEGORY_GROUPS.keys())[i]
    for lang in LANGUAGES for i in range(len(CATEGORY_GROUPS))
}
CATEGORY_GROUP_SUBCATEGORY_LABELS = {
    lang: {
        CATEGORY_GROUP_TRANSLATIONS[lang][i]: [CATEGORY_TRANSLATIONS[lang][CATEGORIES.index(c)] for c in cats]
        for i, cats in enumerate(CATEGORY_GROUPS.values())
    }
    for lang in LANGUAGES
}
CATEGORY_BACK_LABELS = {"uz": "⬅️ Kategoriyalar", "ru": "⬅️ Категории", "en": "⬅️ Categories"}

# =========================================================
# FSM STATES
# =========================================================
class AddProject(StatesGroup):
    title = State()
    category = State()
    description = State()
    file = State()

class DeleteProject(StatesGroup):
    project_id = State()

class SearchProject(StatesGroup):
    query = State()

class ContactAdmin(StatesGroup):
    message = State()

class AdminManage(StatesGroup):
    add_id = State()
    remove_id = State()

# =========================================================
# DATABASE HELPERS
# =========================================================
def _execute(query):
    return query.execute()

async def db(query):
    return await asyncio.to_thread(_execute, query)

async def get_language(user_id: int) -> str:
    try:
        result = await db(
            supabase.table("bot_users").select("language")
            .eq("telegram_id", user_id).limit(1)
        )
        if result.data:
            lang = result.data[0].get("language", "uz")
            return lang if lang in LANGUAGES else "uz"
    except Exception:
        logger.exception("Could not read user language")
    return "uz"

async def save_user(user_id: int, lang: str):
    try:
        await db(supabase.table("bot_users").upsert({
            "telegram_id": user_id,
            "language": lang,
        }, on_conflict="telegram_id"))
    except Exception:
        logger.exception("Could not save user language")

async def is_admin(user_id: int) -> bool:
    if user_id == SUPER_ADMIN_ID:
        return True
    try:
        result = await db(
            supabase.table("bot_admins").select("telegram_id")
            .eq("telegram_id", user_id).limit(1)
        )
        return bool(result.data)
    except Exception:
        logger.exception("Admin check failed")
        return False

# =========================================================
# REQUIRED CHANNEL SUBSCRIPTION
# =========================================================
async def is_subscribed(user_id: int) -> bool:
    """Return True only when Telegram confirms the user joined @producto8."""
    try:
        member = await bot.get_chat_member(chat_id=REQUIRED_CHANNEL, user_id=user_id)
        status = getattr(member.status, "value", member.status)
        if status in ("creator", "administrator", "member"):
            return True
        return status == "restricted" and bool(getattr(member, "is_member", False))
    except Exception:
        logger.exception("Could not verify membership in %s", REQUIRED_CHANNEL)
        raise


def subscription_keyboard(lang: str):
    tr = T.get(lang, T["uz"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=tr["sub_join"], url=REQUIRED_CHANNEL_URL)],
        [InlineKeyboardButton(text=tr["sub_check"], callback_data="check_subscription")],
    ])


async def show_subscription_required(message: Message, lang: str):
    tr = T.get(lang, T["uz"])
    await message.answer(tr["sub_title"], reply_markup=subscription_keyboard(lang))


class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data: dict):
        if not event.from_user:
            return await handler(event, data)

        # /start always reaches its handler so the user sees the subscription prompt.
        if (event.text or "").split(maxsplit=1)[0] == "/start":
            return await handler(event, data)

        # Main and additional admins are allowed to manage the bot without subscribing.
        if await is_admin(event.from_user.id):
            return await handler(event, data)

        lang = await get_language(event.from_user.id)
        try:
            joined = await is_subscribed(event.from_user.id)
        except Exception:
            await event.answer(T[lang]["sub_error"])
            return

        if not joined:
            await show_subscription_required(event, lang)
            return

        return await handler(event, data)


dp.message.middleware(SubscriptionMiddleware())


@dp.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    lang = await get_language(user_id)
    try:
        joined = await is_subscribed(user_id)
    except Exception:
        await callback.answer(T[lang]["sub_error"], show_alert=True)
        return

    if not joined:
        await callback.answer(T[lang]["sub_required"], show_alert=True)
        return

    await callback.answer(T[lang]["sub_ok"])
    await callback.message.answer(
        "🚀 AUTOCAD PROJECTS Mini App'ni ochish uchun tugmani bosing:",
        reply_markup=ReplyKeyboardRemove(),
    )
    await callback.message.answer(
        "🚀 AUTOCAD PROJECTS",
        reply_markup=mini_app_keyboard(),
    )


# =========================================================
# KEYBOARDS
# =========================================================
def language_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=label)] for label in LANGUAGES.values()],
        resize_keyboard=True,
        is_persistent=True,
    )

def mini_app_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🚀 Mini App'ni ochish",
            web_app=WebAppInfo(url=f"{BASE_URL}/app"),
        )]
    ])


def main_keyboard(lang: str, admin: bool = False):
    # All navigation and administration now live inside the Mini App.
    # Remove any legacy Telegram reply keyboard for every user.
    return ReplyKeyboardRemove()

def admin_manage_keyboard(lang: str):
    t = T[lang]
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t["admin_add"])],
            [KeyboardButton(text=t["admin_remove"])],
            [KeyboardButton(text=t["back"])],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )

def category_keyboard(lang: str):
    names = CATEGORY_GROUP_TRANSLATIONS[lang]
    rows = []
    for i in range(0, len(names), 2):
        row = [KeyboardButton(text=names[i])]
        if i + 1 < len(names):
            row.append(KeyboardButton(text=names[i + 1]))
        rows.append(row)
    rows.append([KeyboardButton(text=T[lang]["cancel"])])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def subcategory_keyboard(group_key: str, lang: str):
    group_label = CATEGORY_GROUP_TRANSLATIONS[lang][list(CATEGORY_GROUPS).index(group_key)]
    names = CATEGORY_GROUP_SUBCATEGORY_LABELS[lang][group_label]
    rows = [[KeyboardButton(text=name)] for name in names]
    rows.append([KeyboardButton(text=CATEGORY_BACK_LABELS[lang])])
    rows.append([KeyboardButton(text=T[lang]["cancel"])])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

def flow_keyboard(lang: str, skip: bool = False):
    rows = []
    if skip:
        rows.append([KeyboardButton(text=T[lang]["skip"])])
    rows.append([KeyboardButton(text=T[lang]["cancel"])])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

async def show_main(message: Message):
    # The bot is only a launcher; all features are in the Mini App.
    await message.answer(
        "🚀 AUTOCAD PROJECTS Mini App'ni oching:",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("AUTOCAD PROJECTS", reply_markup=mini_app_keyboard())

# =========================================================
# START / LANGUAGE SELECTION
# =========================================================
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    lang = await get_language(message.from_user.id)
    # Always clear stale reply keyboards from earlier bot versions, including
    # when the user still needs to pass the channel subscription check.
    await message.answer(
        "🚀 AUTOCAD PROJECTS",
        reply_markup=ReplyKeyboardRemove(),
    )

    if not await is_admin(message.from_user.id):
        try:
            if not await is_subscribed(message.from_user.id):
                await show_subscription_required(message, lang)
                return
        except Exception:
            await message.answer(T[lang]["sub_error"])
            return

    await save_user(message.from_user.id, lang)
    # Telegram requires one explicit tap on the Web App launch button.
    await message.answer(
        "🚀 AUTOCAD PROJECTS Mini App'ni ochish uchun tugmani bosing:",
        reply_markup=mini_app_keyboard(),
    )

@dp.message(F.text.in_(list(LANGUAGES.values())))
async def choose_language(message: Message, state: FSMContext):
    lang = next(code for code, label in LANGUAGES.items() if label == message.text)
    await save_user(message.from_user.id, lang)
    await state.clear()
    await message.answer(
        T[lang]["language_saved"] + "\n\n🚀 AUTOCAD PROJECTS Mini App'ni oching.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("AUTOCAD PROJECTS", reply_markup=mini_app_keyboard())

@dp.message(Command("cancel"))
async def cancel_command(message: Message, state: FSMContext):
    await state.clear()
    lang = await get_language(message.from_user.id)
    await message.answer(
        T[lang]["cancelled"] + "\n🚀 AUTOCAD PROJECTS Mini App'ni oching.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("AUTOCAD PROJECTS", reply_markup=mini_app_keyboard())

# =========================================================
# GENERAL MENU ROUTER
# =========================================================
@dp.message(StateFilter(None), F.text)
async def general_menu_router(message: Message, state: FSMContext):
    # The Telegram chat is only a Mini App launcher. Ignore legacy menu labels.
    await show_main(message)


@dp.message(AddProject.title)
async def add_project_title(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    if message.text == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    title = (message.text or "").strip()
    if not title or len(title) > 200:
        await message.answer(T[lang]["enter_title"])
        return
    await state.update_data(title=title)
    await state.set_state(AddProject.category)
    await message.answer(T[lang]["enter_category"], reply_markup=category_keyboard(lang))

@dp.message(AddProject.category)
async def add_project_category(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    if message.text == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    selected = (message.text or "").strip()
    if selected in CATEGORY_GROUP_TO_KEY:
        await message.answer(selected, reply_markup=subcategory_keyboard(CATEGORY_GROUP_TO_KEY[selected], lang))
        return
    if selected == CATEGORY_BACK_LABELS[lang]:
        await message.answer(T[lang]["enter_category"], reply_markup=category_keyboard(lang))
        return
    category = CATEGORY_TO_CANONICAL.get(selected)
    if not category:
        await message.answer(T[lang]["invalid_category"], reply_markup=category_keyboard(lang))
        return
    await state.update_data(category=category)
    await state.set_state(AddProject.description)
    await message.answer(T[lang]["enter_description"], reply_markup=flow_keyboard(lang, skip=True))

@dp.message(AddProject.description, F.text)
async def add_project_description(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    text = (message.text or "").strip()
    if text == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    description = "" if text == T[lang]["skip"] else text[:3000]
    await state.update_data(description=description)
    await state.set_state(AddProject.file)
    await message.answer(T[lang]["send_file"], reply_markup=ReplyKeyboardRemove())

@dp.message(AddProject.file, F.document)
async def add_project_file(message: Message, state: FSMContext):
    user_id = message.from_user.id
    lang = await get_language(user_id)
    if not await is_admin(user_id):
        await state.clear()
        await message.answer(T[lang]["admin_only"])
        return
    data = await state.get_data()
    try:
        caption = (
            f"📁 {data['title']}\n📂 {data['category']}\n\n"
            f"{data.get('description', '')}"
        )[:1024]
        channel_message = await bot.send_document(
            chat_id=CHANNEL_ID,
            document=message.document.file_id,
            caption=caption,
        )
        saved_file_id = channel_message.document.file_id
        await db(supabase.table("projects").insert({
            "title": data["title"],
            "category": data["category"],
            "description": data.get("description", ""),
            "telegram_file_id": saved_file_id,
            "download_count": 0,
        }))
        await state.clear()
        await message.answer(T[lang]["saved"], reply_markup=main_keyboard(lang, True))
    except Exception:
        logger.exception("Project upload failed")
        await message.answer(T[lang]["save_error"])

@dp.message(AddProject.file)
async def add_project_invalid_file(message: Message):
    lang = await get_language(message.from_user.id)
    if message.text == T[lang]["cancel"]:
        await message.answer(T[lang]["cancelled"], reply_markup=main_keyboard(lang, True))
        return
    await message.answer(T[lang]["invalid_file"])

# =========================================================
# DELETE PROJECT FLOW
# =========================================================
@dp.message(DeleteProject.project_id)
async def delete_project_by_id(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    raw = (message.text or "").strip()
    if raw == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    if not raw.isdigit():
        await message.answer(T[lang]["bad_id"])
        return
    try:
        existing = await db(
            supabase.table("projects").select("id")
            .eq("id", int(raw)).limit(1)
        )
        if not existing.data:
            await message.answer(T[lang]["project_missing"])
            return
        await db(supabase.table("projects").delete().eq("id", int(raw)))
        await state.clear()
        await message.answer(T[lang]["deleted"], reply_markup=main_keyboard(lang, True))
    except Exception:
        logger.exception("Project delete failed")
        await message.answer(T[lang]["delete_error"])

# =========================================================
# PROJECT DISPLAY / SEARCH
# =========================================================
async def increment_download(project_id: int):
    try:
        result = await db(
            supabase.table("projects").select("download_count")
            .eq("id", project_id).limit(1)
        )
        count = int(result.data[0].get("download_count") or 0) if result.data else 0
        await db(supabase.table("projects").update({
            "download_count": count + 1
        }).eq("id", project_id))
    except Exception:
        logger.exception("Download counter update failed")

async def send_project(message: Message, project: dict):
    caption = (
        f"📁 {project.get('title', '')}\n"
        f"📂 {project.get('category', '')}\n\n"
        f"{project.get('description') or ''}"
    )[:1024]
    await message.answer_document(
        document=project["telegram_file_id"],
        caption=caption,
    )
    await increment_download(int(project["id"]))

async def send_category_projects(message: Message, category: str, lang: str):
    try:
        result = await db(
            supabase.table("projects").select("*")
            .eq("category", category).order("id", desc=True).limit(20)
        )
        projects = result.data or []
        if not projects:
            await message.answer(T[lang]["no_projects"])
            return
        for project in projects:
            await send_project(message, project)
    except Exception:
        logger.exception("Category project listing failed")
        await message.answer(T[lang]["error"])

@dp.message(SearchProject.query)
async def search_projects(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    query = (message.text or "").strip()
    if query == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    if not query:
        await message.answer(T[lang]["search_prompt"])
        return
    try:
        await message.answer(T[lang]["searching"])
        result = await db(
            supabase.table("projects").select("*")
            .ilike("title", f"%{query}%")
            .order("id", desc=True).limit(10)
        )
        projects = result.data or []
        await state.clear()
        if not projects:
            await message.answer(T[lang]["not_found"], reply_markup=main_keyboard(lang, await is_admin(message.from_user.id)))
            return
        await message.answer(T[lang]["search_results"])
        for project in projects:
            await send_project(message, project)
        await message.answer(T[lang]["back"], reply_markup=main_keyboard(lang, await is_admin(message.from_user.id)))
    except Exception:
        logger.exception("Project search failed")
        await state.clear()
        await message.answer(T[lang]["error"])

async def show_projects(message: Message, lang: str):
    try:
        result = await db(
            supabase.table("projects").select("id,title,category")
            .order("id", desc=True).limit(50)
        )
        projects = result.data or []
        if not projects:
            await message.answer(T[lang]["no_projects"])
            return
        lines = [T[lang]["projects_title"], ""]
        for project in projects:
            lines.append(f"ID: {project['id']} | {project['title']} | {project['category']}")
        await message.answer("\n".join(lines)[:4000])
    except Exception:
        logger.exception("Project list failed")
        await message.answer(T[lang]["error"])

# =========================================================
# CONTACT ADMIN
# =========================================================
@dp.message(ContactAdmin.message)
async def contact_admin(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    if not message.text:
        await message.answer(T[lang]["contact_prompt"])
        return
    if message.text.strip() == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    user = message.from_user
    body = T[lang]["user_message"].format(
        id=user.id, name=user.full_name, text=message.text
    )
    try:
        result = await db(supabase.table("bot_admins").select("telegram_id"))
        admin_ids = {int(row["telegram_id"]) for row in (result.data or [])}
        admin_ids.add(SUPER_ADMIN_ID)
        delivered = False
        for admin_id in admin_ids:
            try:
                await bot.send_message(admin_id, body)
                delivered = True
            except Exception:
                logger.warning("Could not deliver message to admin %s", admin_id)
        await state.clear()
        await message.answer(
            T[lang]["contact_sent"] if delivered else T[lang]["contact_failed"],
            reply_markup=main_keyboard(lang, await is_admin(user.id)),
        )
    except Exception:
        logger.exception("Contact admin failed")
        await message.answer(T[lang]["contact_failed"])

@dp.message(Command("reply"))
async def reply_to_user(message: Message):
    lang = await get_language(message.from_user.id)
    if not await is_admin(message.from_user.id):
        await message.answer(T[lang]["admin_only"])
        return
    parts = (message.text or "").split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        await message.answer(T[lang]["reply_help"])
        return
    try:
        await bot.send_message(int(parts[1]), "📨 Admin javobi:\n\n" + parts[2])
        await message.answer(T[lang]["reply_sent"])
    except Exception:
        logger.exception("Reply to user failed")
        await message.answer(T[lang]["reply_failed"])

# =========================================================
# ADMIN MANAGEMENT — MAIN ADMIN ONLY
# =========================================================
@dp.message(AdminManage.add_id)
async def add_admin(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    if message.from_user.id != SUPER_ADMIN_ID:
        await state.clear()
        await message.answer(T[lang]["super_only"])
        return
    raw = (message.text or "").strip()
    if raw == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    if not raw.isdigit():
        await message.answer(T[lang]["bad_id"])
        return
    new_id = int(raw)
    if new_id == SUPER_ADMIN_ID:
        await message.answer(T[lang]["admin_exists"])
        return
    try:
        existing = await db(
            supabase.table("bot_admins").select("telegram_id")
            .eq("telegram_id", new_id).limit(1)
        )
        if existing.data:
            await message.answer(T[lang]["admin_exists"])
        else:
            await db(supabase.table("bot_admins").insert({"telegram_id": new_id}))
            await message.answer(T[lang]["admin_added"])
        await state.clear()
        await message.answer("Boshqaruv Mini App ichiga ko'chirildi.", reply_markup=ReplyKeyboardRemove())
        await message.answer("AUTOCAD PROJECTS", reply_markup=mini_app_keyboard())
    except Exception:
        logger.exception("Add admin failed")
        await message.answer(T[lang]["error"])

@dp.message(AdminManage.remove_id)
async def remove_admin(message: Message, state: FSMContext):
    lang = await get_language(message.from_user.id)
    if message.from_user.id != SUPER_ADMIN_ID:
        await state.clear()
        await message.answer(T[lang]["super_only"])
        return
    raw = (message.text or "").strip()
    if raw == T[lang]["cancel"]:
        await state.clear()
        await show_main(message)
        return
    if not raw.isdigit():
        await message.answer(T[lang]["bad_id"])
        return
    target_id = int(raw)
    if target_id == SUPER_ADMIN_ID:
        await message.answer(T[lang]["super_only"])
        return
    try:
        existing = await db(
            supabase.table("bot_admins").select("telegram_id")
            .eq("telegram_id", target_id).limit(1)
        )
        if not existing.data:
            await message.answer(T[lang]["admin_missing"])
        else:
            await db(supabase.table("bot_admins").delete().eq("telegram_id", target_id))
            await message.answer(T[lang]["admin_removed"])
        await state.clear()
        await message.answer("Boshqaruv Mini App ichiga ko'chirildi.", reply_markup=ReplyKeyboardRemove())
        await message.answer("AUTOCAD PROJECTS", reply_markup=mini_app_keyboard())
    except Exception:
        logger.exception("Remove admin failed")
        await message.answer(T[lang]["error"])

# =========================================================
# TELEGRAM MINI APP — ORDER API
# =========================================================
def validate_telegram_init_data(init_data: str):
    """Validate Telegram Web App initData. Never trust client-supplied user IDs."""
    if not init_data:
        return None
    try:
        from urllib.parse import parse_qsl
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = pairs.pop("hash", None)
        if not received_hash:
            return None
        auth_date = int(pairs.get("auth_date", "0"))
        if abs(time.time() - auth_date) > 86400:
            return None
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret_key = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        calculated = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calculated, received_hash):
            return None
        user = json.loads(pairs.get("user", "{}"))
        return user if isinstance(user, dict) and user.get("id") else None
    except Exception:
        logger.exception("Invalid Telegram Mini App initData")
        return None


async def mini_app_user(request):
    raw = request.headers.get("X-Telegram-Init-Data", "")
    user = validate_telegram_init_data(raw)
    if not user:
        raise web.HTTPUnauthorized(text=json.dumps({"error": "Telegram orqali oching va qayta urinib ko'ring."}), content_type="application/json")
    return user


async def get_order_admin_ids():
    ids = {SUPER_ADMIN_ID}
    try:
        result = await db(supabase.table("bot_admins").select("telegram_id"))
        ids.update(int(row["telegram_id"]) for row in (result.data or []))
    except Exception:
        logger.exception("Could not load order admins from bot_admins")
    return ids


async def create_order_api(request):
    user = await mini_app_user(request)
    try:
        body = await request.json()
        service_type = str(body.get("service_type", "")).strip()[:120]
        request_text = str(body.get("request_text", "")).strip()[:3000]
        reference_number = str(body.get("reference_number", "")).strip()[:20]
        phone = str(body.get("phone", "")).strip()[:30]
        budget = str(body.get("budget", "")).strip()[:120]
        if not service_type or not request_text or not phone:
            return web.json_response({"error": "Xizmat turi, tavsif va telefon raqamini to'ldiring."}, status=400)
        user_id = int(user["id"])
        row = {
            "telegram_id": user_id,
            "request_text": request_text,
            "status": "new",
            "service_type": service_type,
            "phone": phone,
            "budget": budget or None,
            "reference_number": reference_number or None,
        }
        created = await db(supabase.table("project_requests").insert(row))
        if not created.data:
            raise RuntimeError("Supabase did not return created order")
        order = created.data[0]
        order_id = order["id"]
        full_name = " ".join(x for x in [user.get("first_name"), user.get("last_name")] if x) or "Telegram foydalanuvchisi"
        username = f"@{user['username']}" if user.get("username") else "Username yo'q"
        admin_text = (
            f"🆕 YANGI BUYURTMA #{order_id}\n\n"
            f"👤 Mijoz: {full_name}\n🆔 Telegram ID: {user_id}\n"
            f"🔗 {username}\n📞 Telefon: {phone}\n"
            f"🛠 Xizmat: {service_type}\n💰 Byudjet: {budget or 'Kelishiladi'}\n"
            f"🖼 Namuna raqami: {reference_number or 'Ko‘rsatilmagan'}\n\n"
            f"📝 Tavsif:\n{request_text}"
        )
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🤝 Buyurtmani olish", callback_data=f"order_claim:{order_id}")
        ]])
        for admin_id in await get_order_admin_ids():
            try:
                await bot.send_message(admin_id, admin_text, reply_markup=keyboard)
            except Exception:
                logger.warning("Could not notify order admin %s", admin_id)
        return web.json_response({"ok": True, "order_id": order_id})
    except Exception:
        logger.exception("Order creation failed")
        return web.json_response({"error": "Buyurtmani saqlashda xatolik. Keyinroq urinib ko'ring."}, status=500)


@dp.callback_query(F.data.startswith("order_claim:"))
async def claim_order_callback(callback: CallbackQuery):
    admin_id = callback.from_user.id
    if not await is_order_admin(admin_id):
        await callback.answer("Bu amal faqat adminlar uchun.", show_alert=True)
        return
    try:
        order_id = int(callback.data.split(":", 1)[1])
        # Conditional update is atomic: only one admin can change a new order.
        result = await db(
            supabase.table("project_requests").update({
                "status": "taken", "assigned_admin_id": admin_id
            }).eq("id", order_id).eq("status", "new").is_("assigned_admin_id", "null").select("id")
        )
        if not result.data:
            await callback.answer("Bu buyurtma allaqachon olingan yoki mavjud emas.", show_alert=True)
            return
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.answer(f"✅ Admin {admin_id} buyurtma #{order_id} ni qabul qildi.")
        await callback.answer("Buyurtma sizga biriktirildi!")
        try:
            order_result = await db(supabase.table("project_requests").select("telegram_id").eq("id", order_id).limit(1))
            if order_result.data:
                await bot.send_message(int(order_result.data[0]["telegram_id"]), f"✅ Buyurtmangiz #{order_id} admin tomonidan qabul qilindi. Siz bilan Telegram yoki telefon orqali bog'lanishadi.")
        except Exception:
            logger.exception("Could not notify customer about claimed order")
    except Exception:
        logger.exception("Order claim failed")
        await callback.answer("Xatolik yuz berdi. Qayta urinib ko'ring.", show_alert=True)


async def is_order_admin(user_id: int) -> bool:
    if user_id == SUPER_ADMIN_ID:
        return True
    try:
        result = await db(supabase.table("bot_admins").select("telegram_id").eq("telegram_id", user_id).limit(1))
        return bool(result.data)
    except Exception:
        logger.exception("Order admin check failed")
        return False



# =========================================================
# MINI APP — PUBLIC PROJECT CATALOG / DOWNLOAD
# =========================================================
async def public_projects_api(request):
    try:
        result = await db(
            supabase.table("projects")
            .select("id,portfolio_number,title,category,description,created_at,download_count,file_format,preview_image_url,is_completed")
            .order("created_at", desc=True).limit(200)
        )
        return web.json_response({"items": result.data or []})
    except Exception:
        logger.exception("Public project catalog failed")
        return web.json_response({"error": "Katalogni yuklashda xatolik."}, status=500)


async def public_portfolio_api(request):
    try:
        result = await db(
            supabase.table("projects")
            .select("id,portfolio_number,title,category,description,preview_image_url,is_completed,created_at")
            .eq("is_completed", True)
            .not_.is_("preview_image_url", "null")
            .order("id", desc=False).limit(100)
        )
        return web.json_response({"items": result.data or []})
    except Exception:
        logger.exception("Completed portfolio load failed")
        return web.json_response({"error": "Yakunlangan loyihalarni yuklashda xatolik."}, status=500)


async def public_project_download_api(request):
    try:
        project_id = int(request.match_info["project_id"])
        result = await db(
            supabase.table("projects").select("id,title,telegram_file_id,file_format")
            .eq("id", project_id).limit(1)
        )
        if not result.data:
            raise web.HTTPNotFound(text="Loyiha topilmadi.")
        project = result.data[0]
        file_info = await bot.get_file(project["telegram_file_id"])
        file_stream = await bot.download_file(file_info.file_path)
        filename = (project.get("title") or f"project-{project_id}").replace("/", "-")
        ext = project.get("file_format") or "dwg"
        response = web.StreamResponse(headers={
            "Content-Type": "application/octet-stream",
            "Content-Disposition": f'attachment; filename="{filename}.{ext}"'
        })
        await response.prepare(request)
        while True:
            chunk = file_stream.read(64 * 1024)
            if not chunk:
                break
            await response.write(chunk)
        await response.write_eof()
        try:
            current = int(project.get("download_count") or 0)
            await db(supabase.table("projects").update({"download_count": current + 1}).eq("id", project_id))
        except Exception:
            logger.warning("Could not increment project download counter")
        return response
    except web.HTTPException:
        raise
    except Exception:
        logger.exception("Project download failed")
        return web.json_response({"error": "Faylni yuklab bo'lmadi."}, status=500)


# =========================================================
# MINI APP — ADMIN DASHBOARD API
# =========================================================
async def require_mini_admin(request):
    user = await mini_app_user(request)
    user_id = int(user["id"])
    if not await is_admin(user_id):
        raise web.HTTPForbidden(text=json.dumps({"error": "Admin huquqi talab qilinadi."}), content_type="application/json")
    return user

async def admin_dashboard_api(request):
    user = await require_mini_admin(request)
    return web.json_response({"ok": True, "super_admin": int(user["id"]) == SUPER_ADMIN_ID})

async def admin_projects_api(request):
    await require_mini_admin(request)
    if request.method == "GET":
        result = await db(supabase.table("projects").select("id,portfolio_number,title,category,description,created_at,download_count,file_format,preview_image_url,is_completed").order("created_at", desc=True).limit(100))
        return web.json_response({"items": result.data or []})
    if request.method == "POST":
        reader = await request.multipart()
        fields = {}
        uploaded = None
        preview_uploaded = None
        filename = "project-file"
        preview_filename = "preview-image"
        while True:
            part = await reader.next()
            if part is None:
                break
            if part.name == "file":
                filename = part.filename or filename
                uploaded = await part.read(decode=False)
            elif part.name == "preview_image":
                preview_filename = part.filename or preview_filename
                preview_uploaded = await part.read(decode=False)
            else:
                fields[part.name] = (await part.text()).strip()
        title = fields.get("title", "")[:200]
        category = fields.get("category", "")[:120]
        description = fields.get("description", "")[:3000]
        is_completed = fields.get("is_completed", "false").lower() in {"1", "true", "on", "yes"}
        if not title or not category or not uploaded:
            return web.json_response({"error": "Loyiha nomi, kategoriya va fayl majburiy."}, status=400)
        if preview_uploaded and len(preview_uploaded) > 8 * 1024 * 1024:
            return web.json_response({"error": "Rasm hajmi 8 MB dan oshmasin."}, status=400)
        preview_url = None
       
        if preview_uploaded:
            ext_img = preview_filename.rsplit(".", 1)[-1].lower() if "." in preview_filename else "jpg"
            if ext_img not in {"jpg", "jpeg", "png", "webp"}:
                return web.json_response({"error": "Rasm formati JPG, PNG yoki WEBP bo‘lishi kerak."}, status=400)

            storage_path = f"project-previews/{uuid.uuid4().hex}.{ext_img}"
            mime = mimetypes.guess_type(preview_filename)[0] or "image/jpeg"

            temp_preview_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="wb", suffix=f".{ext_img}", delete=False
                ) as temp_preview:
                    temp_preview.write(bytes(preview_uploaded))
                    temp_preview_path = temp_preview.name

                supabase.storage.from_("project-previews").upload(
                    storage_path,
                    temp_preview_path,
                    file_options={"content-type": mime, "upsert": "true"}
                )

                preview_url = supabase.storage.from_("project-previews").get_public_url(storage_path)

            finally:
                if temp_preview_path and os.path.exists(temp_preview_path):
                    os.remove(temp_preview_path)

            preview_url = supabase.storage.from_("project-previews").get_public_url(storage_path)
        from aiogram.types import BufferedInputFile
        sent = await bot.send_document(CHANNEL_ID, BufferedInputFile(uploaded, filename=filename), caption=f"📐 {title}\n📂 {category}\n{description}")
        file_id = sent.document.file_id
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        result = await db(supabase.table("projects").insert({
            "title": title, "category": category, "description": description or None,
            "telegram_file_id": file_id, "file_format": ext or None,
            "preview_image_url": preview_url, "is_completed": is_completed,
        }).select("id,title,category,preview_image_url,is_completed"))
        return web.json_response({"ok": True, "project": (result.data or [None])[0]})
    if request.method == "DELETE":
        body = await request.json()
        project_id = int(body.get("id", 0))
        if not project_id:
            return web.json_response({"error": "Loyiha ID noto'g'ri."}, status=400)
        await db(supabase.table("projects").delete().eq("id", project_id))
        return web.json_response({"ok": True})

async def admin_orders_api(request):
    await require_mini_admin(request)
    if request.method == "GET":
        result = await db(supabase.table("project_requests").select("*").order("created_at", desc=True).limit(100))
        return web.json_response({"items": result.data or []})
    body = await request.json()
    order_id = int(body.get("id", 0))
    status = str(body.get("status", ""))
    allowed = {"taken", "in_progress", "completed", "cancelled", "new"}
    if not order_id or status not in allowed:
        return web.json_response({"error": "Buyurtma yoki holat noto'g'ri."}, status=400)
    user = await mini_app_user(request)
    uid = int(user["id"])
    update = {"status": status, "updated_at": "now()"}
    if status == "taken":
        update["assigned_admin_id"] = uid
        # Claim only if not yet assigned; avoids two admins taking the same order.
        changed = await db(supabase.table("project_requests").update({"status": "taken", "assigned_admin_id": uid}).eq("id", order_id).eq("status", "new").is_("assigned_admin_id", "null").select("id,telegram_id"))
        if not changed.data:
            return web.json_response({"error": "Buyurtma allaqachon olingan yoki mavjud emas."}, status=409)
        customer_id = int(changed.data[0]["telegram_id"])
        try:
            await bot.send_message(customer_id, f"✅ Buyurtmangiz #{order_id} admin tomonidan qabul qilindi. Siz bilan Telegram yoki telefon orqali bog'lanishadi.")
        except Exception:
            logger.warning("Could not notify customer for order %s", order_id)
        return web.json_response({"ok": True})
    q = supabase.table("project_requests").update({"status": status}).eq("id", order_id)
    if status != "new":
        q = q.eq("assigned_admin_id", uid)
    await db(q)
    return web.json_response({"ok": True})

async def admin_admins_api(request):
    user = await require_mini_admin(request)
    if int(user["id"]) != SUPER_ADMIN_ID:
        raise web.HTTPForbidden(text=json.dumps({"error": "Faqat bosh admin."}), content_type="application/json")
    if request.method == "GET":
        result = await db(supabase.table("bot_admins").select("telegram_id,created_at").order("created_at"))
        rows = result.data or []
        if not any(int(row.get("telegram_id", 0)) == SUPER_ADMIN_ID for row in rows):
            rows.insert(0, {"telegram_id": SUPER_ADMIN_ID, "created_at": None, "is_super_admin": True})
        items = []
        for row in rows:
            admin_id = int(row["telegram_id"])
            item = {**row, "telegram_id": admin_id, "username": None, "first_name": None}
            try:
                chat = await bot.get_chat(admin_id)
                item["username"] = getattr(chat, "username", None)
                item["first_name"] = getattr(chat, "first_name", None)
            except Exception:
                logger.info("Admin profile unavailable for Telegram ID %s", admin_id)
            items.append(item)
        return web.json_response({"items": items})
    body = await request.json()
    target = int(body.get("telegram_id", 0))
    if not target or target == SUPER_ADMIN_ID:
        return web.json_response({"error": "Telegram ID noto'g'ri."}, status=400)
    if request.method == "POST":
        await db(supabase.table("bot_admins").upsert({"telegram_id": target}))
    else:
        await db(supabase.table("bot_admins").delete().eq("telegram_id", target))
    return web.json_response({"ok": True})


# =========================================================
# WEBHOOK / SERVER
# =========================================================
async def handle_webhook(request: web.Request):
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if secret != WEBHOOK_SECRET:
        raise web.HTTPForbidden()
    try:
        payload = await request.json()
        update = Update.model_validate(payload, context={"bot": bot})
        await dp.feed_update(bot, update)
        return web.Response(text="OK")
    except Exception:
        logger.exception("Webhook update error")
        raise

async def on_startup(app: web.Application):
    await bot.set_webhook(
        url=f"{BASE_URL}{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET,
    )
    logger.info("Telegram webhook configured")
    try:
        await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="AutoCAD App", web_app=WebAppInfo(url=f"{BASE_URL}/app")))
    except Exception:
        logger.exception("Could not configure Telegram Mini App menu button")

async def on_shutdown(app: web.Application):
    await bot.session.close()
    logger.info("Bot stopped")

app = web.Application()
app.router.add_get("/", lambda request: web.Response(text="AutoCAD Projects Bot is running"))
app.router.add_post(WEBHOOK_PATH, handle_webhook)
async def mini_app_index(request):
    return web.FileResponse(
        MINI_APP_DIR / "index.html",
        headers={"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"},
    )

app.router.add_get("/app", mini_app_index)
app.router.add_get("/app/", mini_app_index)

# Serve the six premium category background images used by mini_app/style.css.
async def mini_app_asset(request):
    filename = request.match_info["filename"]
    allowed_assets = {
        "building.webp", "interior.webp", "infra.webp",
        "structure.webp", "landscape.webp", "materials.webp",
        "brand-mark.svg", "brand-mark.png", "hero-brand.jpg",
        "hero-blueprint.webp",
    }
    if filename not in allowed_assets:
        raise web.HTTPNotFound()
    asset_path = MINI_APP_DIR / "assets" / filename
    if not asset_path.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(
        asset_path,
        headers={"Cache-Control": "public, max-age=86400"},
    )

app.router.add_get("/app/assets/{filename}", mini_app_asset)
app.router.add_get(
    "/app/style.css",
    lambda request: web.FileResponse(
        MINI_APP_DIR / "style.css",
        headers={"Content-Type": "text/css; charset=utf-8", "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"},
    ),
)
app.router.add_get(
    "/app/app.js",
    lambda request: web.FileResponse(
        MINI_APP_DIR / "app.js",
        headers={"Content-Type": "application/javascript; charset=utf-8", "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"},
    ),
)
app.router.add_get("/api/projects", public_projects_api)
app.router.add_get("/api/portfolio", public_portfolio_api)
app.router.add_get("/api/projects/{project_id}/download", public_project_download_api)
app.router.add_post("/api/orders", create_order_api)
app.router.add_get("/api/admin/me", admin_dashboard_api)
app.router.add_route("GET", "/api/admin/projects", admin_projects_api)
app.router.add_route("POST", "/api/admin/projects", admin_projects_api)
app.router.add_route("DELETE", "/api/admin/projects", admin_projects_api)
app.router.add_route("GET", "/api/admin/orders", admin_orders_api)
app.router.add_route("PATCH", "/api/admin/orders", admin_orders_api)
app.router.add_route("GET", "/api/admin/admins", admin_admins_api)
app.router.add_route("POST", "/api/admin/admins", admin_admins_api)
app.router.add_route("DELETE", "/api/admin/admins", admin_admins_api)
app.on_startup.append(on_startup)
app.on_cleanup.append(on_shutdown)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "10000"))
    web.run_app(app, host="0.0.0.0", port=port)
