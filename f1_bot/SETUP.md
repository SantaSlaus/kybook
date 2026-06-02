# Инструкция по запуску F1 News Bot

Этот бот собирает новости Формулы 1 с сайтов F1News.ru и Championat.com и публикует их в ваш Telegram канал.

## Шаг 1: Создание бота в Telegram

1. Найдите бота [@BotFather](https://t.me/botfather) в Telegram.
2. Отправьте команду `/newbot`.
3. Введите название бота (например, `My F1 News Bot`).
4. Введите юзернейм бота (должен заканчиваться на `_bot`, например `f1_news_aggregator_bot`).
5. Вы получите **API TOKEN**. Сохраните его, он понадобится позже.
6. Добавьте вашего бота в ваш Telegram канал как **Администратора** с правом публикации сообщений.

## Шаг 2: Подготовка VPS (Linux)

Подключитесь к вашему серверу по SSH и выполните следующие команды:

1. **Обновите пакеты:**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Установите Python и необходимые инструменты:**
   ```bash
   sudo apt install python3 python3-pip python3-venv git -y
   ```

3. **Создайте папку для бота и перейдите в неё:**
   ```bash
   mkdir f1_bot
   cd f1_bot
   ```

4. **Создайте виртуальное окружение:**
   ```bash
   python3 -m venv venv
   ```

5. **Активируйте виртуальное окружение:**
   ```bash
   source venv/bin/activate
   ```

## Шаг 3: Установка и настройка бота

1. **Создайте файл с зависимостями:**
   ```bash
   nano requirements.txt
   ```
   *Скопируйте и вставьте содержимое из нашего проекта, затем нажмите `Ctrl+O`, `Enter`, `Ctrl+X`.*

2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Создайте файл с кодом бота:**
   ```bash
   nano bot.py
   ```
   *Скопируйте и вставьте код бота, затем сохраните (`Ctrl+O`, `Enter`, `Ctrl+X`).*

4. **Настройте переменные окружения:**
   ```bash
   nano .env
   ```
   Вставьте следующие строки, заменив данные на свои:
   ```env
   TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
   TELEGRAM_CHANNEL_ID=@ваш_юзернейм_канала
   ```
   *(Если у канала нет юзернейма, укажите его ID, например `-100123456789`)*

## Шаг 4: Настройка автозапуска (Systemd)

Чтобы бот работал 24/7 и запускался сам после перезагрузки сервера:

1. **Создайте файл сервиса:**
   ```bash
   sudo nano /etc/systemd/system/f1bot.service
   ```

2. **Вставьте следующее содержимое** (замените `имя_пользователя` на ваше имя пользователя в Linux, обычно `root` или `ubuntu`):
   ```ini
   [Unit]
   Description=F1 News Telegram Bot
   After=network.target

   [Service]
   User=имя_пользователя
   WorkingDirectory=/home/имя_пользователя/f1_bot
   ExecStart=/home/имя_пользователя/f1_bot/venv/bin/python bot.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

3. **Запустите сервис:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable f1bot
   sudo systemctl start f1bot
   ```

4. **Проверить статус бота:**
   ```bash
   sudo systemctl status f1bot
   ```

Теперь ваш бот работает в фоновом режиме и будет проверять новости каждые 10 минут!
