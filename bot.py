Записи
import telebot
import yt_dlp
import os

# СЮДА ВСТАВЬ СВОЙ ТОКЕН ОТ BOTFATHER ВНУТРЬ КАВЫЧЕК
TOKEN = '8779035845:AAFl6MggAoGyMoftp8BxnLKn8V2h_HXgHXM'
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "👋 Привет! Отправь мне ссылку на видео (например, из TikTok или YouTube), и я попробую его скачать.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    url = message.text

    # Проверяем, похоже ли сообщение на ссылку
    if "http://" not in url and "https://" not in url:
        bot.reply_to(message, "⚠️ Пожалуйста, отправь правильную ссылку.")
        return

    # Отправляем сообщение, что процесс пошел
    status_msg = bot.reply_to(message, "⏳ Ищу видео... Подожди немного, скачивание может занять время.")

    try:
        # Настройки для скачивания (качаем лучшее качество до 50МБ, так как у Telegram лимит)
        ydl_opts = {
            'format': 'best',
            'outtmpl': 'downloaded_video.%(ext)s', # Имя файла
            'quiet': True,
            'noplaylist': True,
            'max_filesize': 50000000, # Лимит 50 МБ
        }

        # Скачиваем видео во временный файл
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        # Меняем статус
        bot.edit_message_text("✅ Видео скачано! Отправляю тебе...", 
                              chat_id=message.chat.id, message_id=status_msg.message_id)

        # Отправляем видео в Телеграм
        with open(filename, 'rb') as video_file:
            bot.send_video(message.chat.id, video_file, reply_to_message_id=message.message_id)

        # Удаляем видео с телефона, чтобы не засорять память
        os.remove(filename)

    except Exception as e:
        # Если что-то пошло не так (например, сайт заблокировал скачивание)
        bot.edit_message_text(f"❌ Не удалось скачать видео.\nВозможно, оно приватное, слишком большое или сайт блокирует ботов.", 
                              chat_id=message.chat.id, message_id=status_msg.message_id)

print("Бот успешно запущен! Открой Телеграм и напиши ему.")
# Эта команда заставляет бота работать бесконечно и ждать сообщения
bot.polling(none_stop=True)

