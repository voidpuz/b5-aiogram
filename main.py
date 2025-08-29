import os
import sys
import logging
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import CommandStart
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User
from app.database import AsyncSessionLocal
from app.middlewares import DbSessionMiddleware

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')

bot = Bot(
    token=BOT_TOKEN
)

dp = Dispatcher()
dp.update.middleware(DbSessionMiddleware(session_factory=AsyncSessionLocal))

@dp.message(CommandStart())
async def start_handler(
    message: Message,
    session: AsyncSession
    ) -> None:
    stmt = select(User).where(User.telegram_id==message.from_user.id)
    result = await session.execute(stmt)
    is_already_registered = result.scalar_one_or_none()
    print(message.from_user)
    if not is_already_registered:
        user = User(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
            phone=message.from_user.phone_number if hasattr(message.from_user, 'phone_number') else None
        )
        session.add(user)
        await session.commit()

        await message.answer(f"Hello <b>{message.from_user.first_name}!</b> Welcome to our bot!")
    else:
        await message.answer(f"Welcome our loyal user <b>{message.from_user.first_name}!</b>")



# ------- Main runtime code


async def main() -> None:
    # Initialize Bot instance with default bot properties which will be passed to all API calls
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    # And the run events dispatching
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
