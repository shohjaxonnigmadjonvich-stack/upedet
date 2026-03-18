import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
import logging

TOKEN = '8516331608:AAFH7wpmZpyRC8n91vvTSXPhN3f4kLwzE6U'
logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()


products = {
    1: {'name': 'iPhone 17 Pro', 'price': 1200},
    2: {'name': 'AirPods Max 2', 'price': 550},
    3: {'name': 'MacBook M4', 'price': 1800},
    4: {'name': 'Apple Watch 10', 'price': 450}
}

carts = {}



def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text=' Katalog', callback_data='catalog')
    kb.button(text=' Savat', callback_data='cart')
    kb.adjust(1)
    return kb.as_markup()

def product_keyboard():
    kb = InlineKeyboardBuilder()
    for pid, product in products.items():
        kb.button(
            text=f"{product['name']} - ${product['price']}",
            callback_data=f"product_{pid}"
        )
    kb.button(text='⬅ Orqaga', callback_data='main_menu')
    kb.adjust(1)
    return kb.as_markup()

def buy_keyboard(pid):
    kb = InlineKeyboardBuilder()
    kb.button(text=' Savatga qoʻshish', callback_data=f'add_{pid}')
    kb.button(text='⬅ Katalogga qaytish', callback_data='catalog')
    kb.adjust(1)
    return kb.as_markup()



@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        '.\nKerakli boʻlimni tanlang:',
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == 'main_menu')
async def back_to_main(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        'Asosiy menyu. Boʻlimni tanlang:',
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == 'catalog')
async def show_products(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        ' Mavjud mahsulotlar roʻyxati:',
        reply_markup=product_keyboard()
    )

@dp.callback_query(F.data.startswith('product_'))
async def show_product_details(callback: CallbackQuery):
    await callback.answer()
    pid = int(callback.data.split('_')[1])
    product = products.get(pid)
    
    text = f" **{product['name']}**\n\n Narxi: **${product['price']}**\n\n Sifat kafolatlangan!"
    await callback.message.edit_text(
        text, 
        reply_markup=buy_keyboard(pid),
        parse_mode="Markdown"
    )

@dp.callback_query(F.data.startswith('add_'))
async def add_to_cart(callback: CallbackQuery):
    pid = int(callback.data.split('_')[1])
    user_id = callback.from_user.id
    
    if user_id not in carts:
        carts[user_id] = []
    
    carts[user_id].append(pid)
    
    await callback.answer(' Savatga qoʻshildi!')

@dp.callback_query(F.data == 'cart')
async def show_cart(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    user_cart = carts.get(user_id, [])
    
    kb = InlineKeyboardBuilder()
    
    if not user_cart:
        text = " Savatingiz hozircha bo'sh."
    else:
        summary = " **Bizning savatimiz:**\n\n"
        total_price = 0
        for pid in user_cart:
            product = products[pid]
            summary += f"• {product['name']} - ${product['price']}\n"
            total_price += product['price']
        
        text = f"{summary}\n **Jami: ${total_price}**"
        kb.button(text='🗑 Savatni tozalash', callback_data='clear_cart')
    
    kb.button(text='⬅ Orqaga', callback_data='main_menu')
    kb.adjust(1)
    
    try:
        await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="Markdown")
    except TelegramBadRequest:
        
        pass

@dp.callback_query(F.data == 'clear_cart')
async def clear_cart(callback: CallbackQuery):
    user_id = callback.from_user.id
    if user_id in carts:
        carts[user_id] = []
    await callback.answer(" Savat tozalandi!")
    await show_cart(callback) 

@dp.callback_query(F.data == 'menu')
async def back_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        'Asosiy menyu. Bolim tanlang:',
     reply_markup=main_menu()
    )
    await callback.answer()




async def main():
    logging.info("Bot ishga tushdi...")
    await bot.delete_webhook(drop_pending_updates=True)
    print(" Bot muvaffaqiyatli ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())