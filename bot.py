# ایمپورت‌های لازم برای اجرای برنامه
# شامل کتابخانه‌های asyncio برای عملیات ناهمگام، random برای تولید اعداد تصادفی، timedelta برای محاسبات زمانی،
# sqlalchemy برای تعامل با دیتابیس، aiogram برای ساخت بات تلگرام، logging برای لاگینگ،
# و apscheduler برای زمان‌بندی وظایف.
import asyncio
import random
from datetime import timedelta
from sqlalchemy import select, func
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

# تنظیم لاگینگ برای دیباگینگ برنامه
# سطح لاگ را روی DEBUG تنظیم می‌کند و لاگر اصلی را تعریف می‌کند.
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# ایمپورت‌های مربوط به اپلیکیشن
# شامل تنظیمات، دیتابیس، مدل‌ها و کلاینت میکروتیک.
from app.config import TELEGRAM_BOT_TOKEN, ADMIN_IDS
from app.db import get_db
from app.models import User, Plan, UserVPN
from app.mikrotik import MikrotikClient

# تعریف کلاس‌های State برای مدیریت وضعیت‌های FSM (Finite State Machine)
# این کلاس‌ها وضعیت‌های مختلف فرآیندهای ثبت‌نام، خرید، وضعیت، تمدید و کیف پول را تعریف می‌کنند.
# تعریف کلاس‌های State برای ویرایش پروفایل
class EditProfile(StatesGroup):
    selecting_action = State()
    editing_name = State()
    editing_username = State()

class UserRegistration(StatesGroup):
    waiting_for_name = State()
    waiting_for_username = State()

class BuyProcess(StatesGroup):
    selecting_plan = State()
    confirming_new_user = State()

class StatusProcess(StatesGroup):
    selecting_user = State()

class RenewalProcess(StatesGroup):
    selecting_user = State()
    selecting_plan = State()

class WalletProcess(StatesGroup):
    selecting_user = State()
    entering_amount = State()

# ایجاد Dispatcher برای مدیریت هندلرها
dp = Dispatcher()

# ایجاد نمونه از Bot با توکن تلگرام
bot = Bot(token=TELEGRAM_BOT_TOKEN)

# ایجاد کلاینت میکروتیک برای تعامل با روتر
mikrotik_client = MikrotikClient()

# ایجاد Scheduler برای زمان‌بندی وظایف
scheduler = AsyncIOScheduler()

# شروع تابع get_main_menu
# این تابع منوی اصلی بات را ایجاد می‌کند که شامل دکمه‌های خرید پلن، افزایش موجودی، مشاهده وضعیت، کیف پول، تمدید پلن و ویرایش پروفایل است.
# خروجی: InlineKeyboardMarkup
def get_main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="خرید پلن", callback_data="buy")],
        [InlineKeyboardButton(text="افزایش موجودی", callback_data="addbalance")],
        [InlineKeyboardButton(text="مشاهده وضعیت", callback_data="status")],
        [InlineKeyboardButton(text="کیف پول", callback_data="wallet")],
        [InlineKeyboardButton(text="تمدید پلن", callback_data="renewal")],
        [InlineKeyboardButton(text="ویرایش پروفایل", callback_data="edit_profile")]
    ])
    return keyboard
# پایان تابع get_main_menu

# شروع تابع get_or_create_user
# این تابع کاربر را از دیتابیس می‌گیرد یا اگر وجود نداشت، کاربر جدیدی ایجاد می‌کند.
# ورودی‌ها: session (AsyncSession), tg_user (types.User)
# خروجی: User
async def get_or_create_user(session: AsyncSession, tg_user: types.User):
    user = (await session.execute(
        select(User).where(User.telegram_id == tg_user.id)
    )).scalars().first()
    if user is None:
        logger.info(f"Creating new user for telegram_id: {tg_user.id}")
        user = User(
            telegram_id=tg_user.id,
            first_name=getattr(tg_user, "first_name", None),
            last_name=getattr(tg_user, "last_name", None),
            username=None,
            name=None,
            wallet_balance=0,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info(f"New user created: {user.telegram_id}, name={user.name}, username={user.username}")
    else:
        logger.info(f"Existing user found: {user.telegram_id}, name={user.name}, username={user.username}")
    return user
# پایان تابع get_or_create_user

# شروع هندلر cmd_start
# این هندلر برای فرمان /start است. کاربر را چک می‌کند و اگر ثبت‌نام نکرده باشد، فرآیند ثبت‌نام را شروع می‌کند.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, message.from_user)
            logger.info(f"User state after /start: name={user.name}, username={user.username}")
            if user.name and user.username:
                await message.answer(
                    "سلام! 👋\n"
                    "شما قبلاً ثبت‌نام کردید.\n"
                    "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                    reply_markup=get_main_menu()
                )
            else:
                await message.answer("سلام! 👋\nلطفاً اسم خودت رو به فارسی بفرست (مثلاً امیر).")
                await state.set_state(UserRegistration.waiting_for_name)
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_start: {e}")
# پایان هندلر cmd_start

# شروع هندلر process_name
# این هندلر برای دریافت نام کاربر در فرآیند ثبت‌نام است. نام را چک می‌کند و ذخیره می‌کند.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(UserRegistration.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, message.from_user)
            if not all(c in 'ابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی ' for c in message.text.strip()):
                await message.answer("⚠️ اسم باید به فارسی باشد. دوباره امتحان کنید.")
                return
            user.name = message.text.strip()
            await session.commit()
            await session.refresh(user)
            logger.info(f"User name set to: {user.name} for telegram_id: {user.telegram_id}")
            await message.answer("عالی! حالا یه یوزرنیم انگلیسی بفرست (مثلاً amir123).")
            await state.set_state(UserRegistration.waiting_for_username)
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in process_name: {e}")
# پایان هندلر process_name

# شروع هندلر process_username
# این هندلر برای دریافت یوزرنیم کاربر در فرآیند ثبت‌نام است. یوزرنیم را چک می‌کند و ذخیره می‌کند.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(UserRegistration.waiting_for_username)
async def process_username(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, message.from_user)
            username = message.text.strip()
            if not username.isalnum() or not username.isascii():
                await message.answer("⚠️ یوزرنیم باید فقط شامل حروف و اعداد انگلیسی باشد.")
                return
            user.username = username
            await session.commit()
            await session.refresh(user)
            logger.info(f"User username set to: {user.username} for telegram_id: {user.telegram_id}")
            await message.answer(
                f"✅ ثبت‌نام با موفقیت انجام شد!\n"
                f"اسم: {user.name}\n"
                f"یوزرنیم: {user.username}\n"
                "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                reply_markup=get_main_menu()
            )
            await state.clear()
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in process_username: {e}")
# پایان هندلر process_username

# شروع هندلر cmd_buy
# این هندلر برای callback خرید پلن است. چک می‌کند آیا کاربر یوزر VPN دارد یا نه و فرآیند خرید را شروع می‌کند.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data == "buy")
async def cmd_buy(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            logger.info(f"Checking buy for user: name={user.name}, username={user.username}")
            if not user.name or not user.username:
                await callback.message.answer("⚠️ لطفاً ابتدا با /start ثبت‌نام کن.")
                return
            vpn_users = (await session.execute(
                select(UserVPN).where(UserVPN.user_id == user.telegram_id)
            )).scalars().all()
            if vpn_users:
                user_list = "\n".join([f"- {u.username}" for u in vpn_users])
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="بله", callback_data="confirm_new_user_yes")],
                    [InlineKeyboardButton(text="خیر", callback_data="confirm_new_user_no")]
                ])
                await callback.message.answer(
                    f"📋 لیست یوزرهای فعلی:\n{user_list}\n"
                    "می‌خوای یوزر جدید بسازی؟",
                    reply_markup=keyboard
                )
                await state.set_state(BuyProcess.confirming_new_user)
            else:
                await show_plans(callback.message, state, user, session)
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_buy: {e}")
# پایان هندلر cmd_buy

# شروع تابع show_plans
# این تابع پلن‌های موجود را نمایش می‌دهد و وضعیت انتخاب پلن را تنظیم می‌کند.
# ورودی‌ها: message (types.Message), state (FSMContext), user (User), session (AsyncSession)
async def show_plans(message: types.Message, state: FSMContext, user: User, session: AsyncSession):
    plans = (await session.execute(select(Plan))).scalars().all()
    if not plans:
        await message.answer("⚠️ هیچ پلنی توی دیتابیس وجود نداره. لطفاً پلن اضافه کن.")
        return
    if user.has_used_test_plan:
        plans = [p for p in plans if p.price > 0]
    plan_options = {str(i+1): p for i, p in enumerate(plans)}
    plan_display = {
        str(i+1): "پلن تستی یک روزه 100 مگابایت رایگان" if plans[i].price == 0 else f"{plans[i].data_limit_mb // 1024} گیگ / {plans[i].duration_days} روز - {plans[i].price} تومان"
        for i in range(len(plans))
    }
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=plan_display[str(i+1)], callback_data=f"plan_{i+1}")]
        for i in range(len(plans))
    ])
    await message.answer(
        "🖥️ لطفاً یکی از پلن‌های زیر را انتخاب کنید:",
        reply_markup=keyboard
    )
    await state.update_data(user=user, plan_options=plan_options, plan_display=plan_display)
    await state.set_state(BuyProcess.selecting_plan)
# پایان تابع show_plans

# شروع هندلر confirm_new_user
# این هندلر برای تایید ایجاد یوزر جدید در فرآیند خرید است.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("confirm_new_user_"))
async def confirm_new_user(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            if callback.data == "confirm_new_user_yes":
                await show_plans(callback.message, state, user, session)
            elif callback.data == "confirm_new_user_no":
                await callback.message.answer("❌ عملیات لغو شد.")
                await state.clear()
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in confirm_new_user: {e}")
# پایان هندلر confirm_new_user

# شروع هندلر select_plan
# این هندلر برای انتخاب پلن و ایجاد یوزر VPN جدید است. موجودی را چک می‌کند و یوزر را در میکروتیک ایجاد می‌کند.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("plan_"))
async def select_plan(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            data = await state.get_data()
            user = await get_or_create_user(session, callback.from_user)
            plan_options = data["plan_options"]
            plan_display = data["plan_display"]
            selected_plan_key = callback.data.split("_")[1]
            selected_plan = plan_options.get(selected_plan_key)
            if not selected_plan:
                await callback.message.answer("⚠️ پلن نامعتبر!")
                return
            if selected_plan.price == 0 and user.has_used_test_plan:
                await callback.message.answer("⚠️ شما قبلاً یک بار از پلن تستی استفاده کردید و نمی‌توانید دوباره استفاده کنید.")
                return
            total_cost = selected_plan.price
            if user.wallet_balance < total_cost:
                await callback.message.answer(f"💸 موجودی کافی نیست! هزینه {total_cost} تومان نیازه، موجودی فعلی: {user.wallet_balance} تومان")
                return

            random_num = random.randint(1000, 9999)
            vpn_username = f"{user.username.lower()}-{random_num}"
            password = str(random.randint(100000, 999999))
            if mikrotik_client.create_user(vpn_username, password, "default"):
                if mikrotik_client.assign_profile(vpn_username, selected_plan.name):
                    vpn_user = UserVPN(
                        user_id=user.telegram_id,
                        plan_id=selected_plan.id,
                        username=vpn_username,
                        password=password,
                        data_used_mb=0,
                        active=1,
                        expiration_date=func.now() + timedelta(days=selected_plan.duration_days)
                    )
                    session.add(vpn_user)
                    user.wallet_balance -= total_cost
                    await session.commit()
                    await session.refresh(user)
                    if selected_plan.price == 0:
                        user.has_used_test_plan = True
                        await session.commit()
                        await session.refresh(user)
                    await callback.message.answer(
                        f"✅ یوزر جدید با موفقیت ایجاد شد!\n"
                        f"نام کاربری: {vpn_username}\n"
                        f"رمز عبور: {password}\n"
                        f"پلن: {plan_display[selected_plan_key]}\n"
                        f"موجودی باقی‌مانده: {user.wallet_balance} تومان",
                        reply_markup=get_main_menu()
                    )
                else:
                    await callback.message.answer(f"❌ خطا در اساین پروفایل برای {vpn_username}")
                    await session.rollback()
            else:
                await callback.message.answer(f"❌ خطا در ایجاد یوزر {vpn_username}")
                await session.rollback()
            await state.clear()
            await callback.answer()
        except Exception as e:
            await session.rollback()
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in select_plan: {e}")
# پایان هندلر select_plan

# شروع هندلر cmd_status
# این هندلر برای callback مشاهده وضعیت است. لیست یوزرهای VPN را نمایش می‌دهد.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data == "status")
async def cmd_status(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            vpn_users = (await session.execute(
                select(UserVPN).where(UserVPN.user_id == user.telegram_id)
            )).scalars().all()
            if not vpn_users:
                await callback.message.answer("⚠️ هیچ یوزری ندارید. با دکمه 'خرید پلن' یک یوزر بسازید.")
                return
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"{u.username}", callback_data=f"status_user_{i+1}")]
                for i, u in enumerate(vpn_users)
            ])
            await callback.message.answer(
                "📋 لطفاً یوزر مورد نظر را برای چک وضعیت انتخاب کنید:",
                reply_markup=keyboard
            )
            await state.update_data(vpn_users=vpn_users)
            await state.set_state(StatusProcess.selecting_user)
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_status: {e}")
# پایان هندلر cmd_status

# شروع هندلر select_user_for_status
# این هندلر برای انتخاب یوزر و نمایش وضعیت آن از میکروتیک است.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("status_user_"))
async def select_user_for_status(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    vpn_users = data["vpn_users"]
    try:
        selected_key = int(callback.data.split("_")[2]) - 1
        selected_vpn = vpn_users[selected_key]
        stats = mikrotik_client.get_user_stats(selected_vpn.username)
        if stats:
            await callback.message.answer(
                f"📊 وضعیت یوزر {selected_vpn.username}:\n"
                f"زمان استفاده: {stats['uptime']}\n"
                f"دانلود: {stats['download']} بایت\n"
                f"آپلود: {stats['upload']} بایت\n"
                f"زمان پایان: {selected_vpn.expiration_date}",
                reply_markup=get_main_menu()
            )
        else:
            await callback.message.answer("⚠️ آمار پیدا نشد.")
        await state.clear()
        await callback.answer()
    except (ValueError, IndexError):
        await callback.message.answer("⚠️ انتخاب نامعتبر!")
    except Exception as e:
        await callback.message.answer(f"❌ خطا: {e}")
        logger.error(f"Error in select_user_for_status: {e}")
        await state.clear()
# پایان هندلر select_user_for_status

# شروع هندلر cmd_renewal
# این هندلر برای callback تمدید پلن است. لیست یوزرها را نمایش می‌دهد.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data == "renewal")
async def cmd_renewal(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            vpn_users = (await session.execute(
                select(UserVPN).where(UserVPN.user_id == user.telegram_id)
            )).scalars().all()
            if not vpn_users:
                await callback.message.answer("⚠️ هیچ یوزری ندارید. با دکمه 'خرید پلن' یک یوزر بسازید.")
                return
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"{u.username}", callback_data=f"renewal_user_{i+1}")]
                for i, u in enumerate(vpn_users)
            ])
            await callback.message.answer(
                "📋 لطفاً یوزر مورد نظر را انتخاب کنید:",
                reply_markup=keyboard
            )
            await state.update_data(user=user, vpn_users=vpn_users)
            await state.set_state(RenewalProcess.selecting_user)
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_renewal: {e}")
# پایان هندلر cmd_renewal

# شروع هندلر select_user_for_renewal
# این هندلر برای انتخاب یوزر تمدید و نمایش پلن‌های جدید است.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("renewal_user_"))
async def select_user_for_renewal(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            data = await state.get_data()
            vpn_users = data["vpn_users"]
            try:
                selected_key = int(callback.data.split("_")[2]) - 1
                selected_vpn = vpn_users[selected_key]
                plans = (await session.execute(select(Plan))).scalars().all()
                if not plans:
                    await callback.message.answer("⚠️ هیچ پلنی وجود نداره.")
                    return
                user = data["user"]  # از state گرفته شده در cmd_renewal
                if user.has_used_test_plan:
                    plans = [p for p in plans if p.price > 0]
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text=f"{p.name} - {p.price} تومان", callback_data=f"renewal_plan_{i+1}")]
                    for i, p in enumerate(plans)
                ])
                await callback.message.answer(
                    f"🖥️ پلن جدید برای تمدید {selected_vpn.username}:",
                    reply_markup=keyboard
                )
                await state.update_data(selected_vpn=selected_vpn, plan_options={str(i+1): p for i, p in enumerate(plans)})
                await state.set_state(RenewalProcess.selecting_plan)
                await callback.answer()
            except (ValueError, IndexError):
                await callback.message.answer("⚠️ انتخاب نامعتبر!")
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in select_user_for_renewal: {e}")
# پایان هندلر select_user_for_renewal

# شروع هندلر renew_plan
# این هندلر برای انتخاب پلن جدید و تمدید یوزر VPN است. موجودی را چک می‌کند و پروفایل را بروزرسانی می‌کند.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("renewal_plan_"))
async def renew_plan(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            data = await state.get_data()
            user = await get_or_create_user(session, callback.from_user)
            selected_vpn = (await session.execute(
                select(UserVPN).where(UserVPN.user_id == user.telegram_id, UserVPN.username == data["selected_vpn"].username)
            )).scalars().first()
            plan_options = data["plan_options"]
            selected_plan_key = callback.data.split("_")[2]
            selected_plan = plan_options.get(selected_plan_key)
            if not selected_plan:
                await callback.message.answer("⚠️ پلن نامعتبر!")
                return
            if selected_plan.price == 0 and user.has_used_test_plan:
                await callback.message.answer("⚠️ شما قبلاً یک بار از پلن تستی استفاده کردید و نمی‌توانید دوباره استفاده کنید.")
                return
            total_cost = selected_plan.price
            if user.wallet_balance < total_cost:
                await callback.message.answer(f"💸 موجودی کافی نیست! هزینه {total_cost} تومان نیازه، موجودی فعلی: {user.wallet_balance} تومان")
                return

            if mikrotik_client.assign_profile(selected_vpn.username, selected_plan.name):
                selected_vpn.plan_id = selected_plan.id
                selected_vpn.expiration_date = func.now() + timedelta(days=selected_plan.duration_days)
                user.wallet_balance -= total_cost
                await session.commit()
                await session.refresh(user)
                await session.refresh(selected_vpn)
                if selected_plan.price == 0:
                    user.has_used_test_plan = True
                    await session.commit()
                    await session.refresh(user)
                await callback.message.answer(
                    f"✅ تمدید با موفقیت انجام شد!\n"
                    f"یوزر: {selected_vpn.username}\n"
                    f"پلن جدید: {selected_plan.name}\n"
                    f"زمان پایان جدید: {selected_vpn.expiration_date}\n"
                    f"موجودی باقی‌مانده: {user.wallet_balance} تومان",
                    reply_markup=get_main_menu()
                )
            else:
                await callback.message.answer(f"❌ خطا در اساین پروفایل جدید برای {selected_vpn.username}")
            await state.clear()
            await callback.answer()
        except Exception as e:
            await session.rollback()
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in renew_plan: {e}")
# پایان هندلر renew_plan

# شروع تابع check_expirations
# این تابع برای چک کردن انقضای پلن‌ها و ارسال اعلان به کاربران است. هر 6 ساعت اجرا می‌شود.
# بدون ورودی مستقیم، از دیتابیس استفاده می‌کند.
async def check_expirations():
    async with get_db() as session:
        try:
            users = (await session.execute(select(User))).scalars().all()
            from datetime import datetime, timedelta
            import pytz
            current_time = datetime.now(pytz.UTC)
            for user in users:
                vpn_users = (await session.execute(
                    select(UserVPN).where(UserVPN.user_id == user.telegram_id)
                )).scalars().all()
                for vpn in vpn_users:
                    if vpn.expiration_date < current_time:
                        if not vpn.has_notified_expired:
                            await bot.send_message(user.telegram_id, f"⚠️ {user.name} جان، بسته یوزر {vpn.username} تموم شده! لطفاً با دکمه 'تمدید پلن' تمدید کن.")
                            vpn.has_notified_expired = True
                            await session.commit()
                    elif vpn.expiration_date < current_time + timedelta(days=3):
                        if not vpn.has_notified_near_expiry:
                            await bot.send_message(user.telegram_id, f"⏰ {user.name} جان، کمتر از 3 روز به پایان بسته یوزر {vpn.username} مونده. با دکمه 'تمدید پلن' تمدید کن.")
                            vpn.has_notified_near_expiry = True
                            await session.commit()
        except Exception as e:
            logger.error(f"Error in check_expirations: {e}")
# پایان تابع check_expirations

# شروع تابع setup_scheduler
# این تابع scheduler را تنظیم می‌کند تا تابع check_expirations هر 6 ساعت اجرا شود.
async def setup_scheduler():
    scheduler.add_job(check_expirations, IntervalTrigger(hours=6))
    scheduler.start()
# پایان تابع setup_scheduler

# شروع تابع run_immediate_check
# این تابع برای اجرای فوری check_expirations برای تست است (هرچند در کد اصلی استفاده نشده).
async def run_immediate_check():
    await check_expirations()
# پایان تابع run_immediate_check

# شروع هندلر cmd_wallet
# این هندلر برای callback کیف پول است. موجودی کاربر را نمایش می‌دهد.
# ورودی‌ها: callback (types.CallbackQuery)
@dp.callback_query(lambda c: c.data == "wallet")
async def cmd_wallet(callback: types.CallbackQuery):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            if user:
                await callback.message.answer(f"💰 موجودی کیف پول: {user.wallet_balance} تومان", reply_markup=get_main_menu())
            else:
                await callback.message.answer("⚠️ اول /start رو بزن تا ثبت‌نام شی.")
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_wallet: {e}")
# پایان هندلر cmd_wallet

# شروع هندلر cmd_addbalance
# این هندلر برای callback افزایش موجودی است (فقط برای ادمین). لیست کاربران را نمایش می‌دهد.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data == "addbalance")
async def cmd_addbalance(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.message.answer("⛔ دسترسی ادمین ندارید.")
        return

    async with get_db() as session:
        try:
            users = (await session.execute(select(User))).scalars().all()
            if not users:
                await callback.message.answer("هیچ کاربری ثبت نشده.")
                return
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"{u.name} ({u.telegram_id})", callback_data=f"wallet_user_{i+1}")]
                for i, u in enumerate(users)
            ])
            await callback.message.answer(
                "📋 لطفاً کاربر مورد نظر را برای اضافه کردن موجودی انتخاب کنید:",
                reply_markup=keyboard
            )
            await state.update_data(users=users)
            await state.set_state(WalletProcess.selecting_user)
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_addbalance: {e}")
# پایان هندلر cmd_addbalance

# شروع هندلر select_user_for_wallet
# این هندلر برای انتخاب کاربر در فرآیند افزایش موجودی است.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data.startswith("wallet_user_"))
async def select_user_for_wallet(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    users = data["users"]
    try:
        selected_key = int(callback.data.split("_")[2]) - 1
        selected_user = users[selected_key]
        await callback.message.answer(f"کاربر {selected_user.name} ({selected_user.telegram_id}) انتخاب شد.\nمبلغ رو برای اضافه کردن بفرست (مثلاً 10000).")
        await state.update_data(selected_user_id=selected_user.telegram_id)
        await state.set_state(WalletProcess.entering_amount)
        await callback.answer()
    except (ValueError, IndexError):
        await callback.message.answer("⚠️ انتخاب نامعتبر!")
    except Exception as e:
        await callback.message.answer(f"❌ خطا: {e}")
        logger.error(f"Error in select_user_for_wallet: {e}")
# پایان هندلر select_user_for_wallet

# شروع هندلر add_amount_to_wallet
# این هندلر برای دریافت مبلغ و اضافه کردن به موجودی کاربر است.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(WalletProcess.entering_amount)
async def add_amount_to_wallet(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            data = await state.get_data()
            selected_user_id = data["selected_user_id"]
            amount = int(message.text.strip())
            if amount <= 0:
                await message.answer("⚠️ مبلغ باید بیشتر از 0 باشه.")
                return

            user = (await session.execute(
                select(User).where(User.telegram_id == selected_user_id)
            )).scalars().first()
            if not user:
                await message.answer("⚠️ کاربر پیدا نشد.")
                return

            user.wallet_balance += amount
            await session.commit()
            await session.refresh(user)
            await message.answer(f"✅ موجودی کاربر {user.name} ({user.telegram_id}) به {user.wallet_balance} تومان رسید.", reply_markup=get_main_menu())
            await state.clear()
        except ValueError:
            await message.answer("⚠️ لطفاً یه عدد وارد کن.")
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in add_amount_to_wallet: {e}")
            await state.clear()
# پایان هندلر add_amount_to_wallet

# شروع هندلر cmd_edit_profile
# این هندلر برای callback ویرایش پروفایل است. اطلاعات فعلی کاربر را نمایش می‌دهد و گزینه‌های ویرایش را ارائه می‌کند.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data == "edit_profile")
async def cmd_edit_profile(callback: types.CallbackQuery, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, callback.from_user)
            if not user.name or not user.username:
                await callback.message.answer("⚠️ لطفاً ابتدا با /start ثبت‌نام کن.")
                return
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="تغییر نام", callback_data="edit_name")],
                [InlineKeyboardButton(text="تغییر نام کاربری", callback_data="edit_username")],
                [InlineKeyboardButton(text="بازگشت به منوی اصلی", callback_data="back_to_main")]
            ])
            await callback.message.answer(
                f"📝 پروفایل شما:\n"
                f"نام: {user.name}\n"
                f"نام کاربری: {user.username}\n"
                "لطفاً یک گزینه را انتخاب کنید:",
                reply_markup=keyboard
            )
            await state.set_state(EditProfile.selecting_action)
            await callback.answer()
        except Exception as e:
            await callback.message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in cmd_edit_profile: {e}")
# پایان هندلر cmd_edit_profile

# شروع هندلر edit_profile_action
# این هندلر برای مدیریت انتخاب گزینه‌های ویرایش (نام یا نام کاربری) است.
# ورودی‌ها: callback (types.CallbackQuery), state (FSMContext)
@dp.callback_query(lambda c: c.data in ["edit_name", "edit_username", "back_to_main"])
async def edit_profile_action(callback: types.CallbackQuery, state: FSMContext):
    try:
        if callback.data == "edit_name":
            await callback.message.answer("لطفاً نام جدید خود را به فارسی وارد کنید (مثلاً امیر):")
            await state.set_state(EditProfile.editing_name)
        elif callback.data == "edit_username":
            await callback.message.answer("لطفاً نام کاربری جدید را به انگلیسی وارد کنید (مثلاً amir123):")
            await state.set_state(EditProfile.editing_username)
        elif callback.data == "back_to_main":
            await callback.message.answer("به منوی اصلی بازگشتید.", reply_markup=get_main_menu())
            await state.clear()
        await callback.answer()
    except Exception as e:
        await callback.message.answer(f"❌ خطا: {e}")
        logger.error(f"Error in edit_profile_action: {e}")
# پایان هندلر edit_profile_action

# شروع هندلر process_edit_name
# این هندلر برای دریافت و ذخیره نام جدید کاربر است.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(EditProfile.editing_name)
async def process_edit_name(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, message.from_user)
            if not all(c in 'ابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی ' for c in message.text.strip()):
                await message.answer("⚠️ نام باید به فارسی باشد. دوباره امتحان کنید.")
                return
            user.name = message.text.strip()
            await session.commit()
            await session.refresh(user)
            logger.info(f"User name updated to: {user.name} for telegram_id: {user.telegram_id}")
            await message.answer(
                f"✅ نام شما به {user.name} تغییر کرد.\n"
                "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                reply_markup=get_main_menu()
            )
            await state.clear()
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in process_edit_name: {e}")
# پایان هندلر process_edit_name

# شروع هندلر process_edit_username
# این هندلر برای دریافت و ذخیره نام کاربری جدید کاربر است.
# ورودی‌ها: message (types.Message), state (FSMContext)
@dp.message(EditProfile.editing_username)
async def process_edit_username(message: types.Message, state: FSMContext):
    async with get_db() as session:
        try:
            user = await get_or_create_user(session, message.from_user)
            username = message.text.strip()
            if not username.isalnum() or not username.isascii():
                await message.answer("⚠️ نام کاربری باید فقط شامل حروف و اعداد انگلیسی باشد.")
                return
            user.username = username
            await session.commit()
            await session.refresh(user)
            logger.info(f"User username updated to: {user.username} for telegram_id: {user.telegram_id}")
            await message.answer(
                f"✅ نام کاربری شما به {user.username} تغییر کرد.\n"
                "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                reply_markup=get_main_menu()
            )
            await state.clear()
        except Exception as e:
            await message.answer(f"❌ خطا: {e}")
            logger.error(f"Error in process_edit_username: {e}")
# پایان هندلر process_edit_username

# شروع تابع main
# این تابع اصلی برنامه است که scheduler را تنظیم می‌کند و بات را شروع می‌کند.
async def main():
    await setup_scheduler()
    await dp.start_polling(bot)
# پایان تابع main

# بلوک اصلی برنامه برای اجرای main اگر اسکریپت مستقیم اجرا شود.
if __name__ == "__main__":
    asyncio.run(main())
