import telebot
import random
import threading

TOKEN = "8497964879:AAGe7bx7SMECDNT9KEBGOXIqPYJ7n61FWQ8"
SUPPORT_ID = "@YourSupport"
bot = telebot.TeleBot(TOKEN)

MAX_PLAYERS = 8
users = {}  # user_id: {name, coins, league, server_id, alive, role}
servers = []  # server: {id, players, status, votes}
roles = ["ساحره", "دکتر", "کارآگاه", "شهردار", "شهروند ساده", "مافیا", "پدرخوانده", "دکتر لکتر"]
leagues = [
    (0, 99, "🎩 تازه‌کار"),
    (100, 249, "👀 چشم‌تیز"),
    (250, 499, "🎭 مخفی‌کار"),
    (500, 999, "🕵️ کارآگاهان"),
    (1000, 1499, "🧙 ساحران"),
    (1500, 2499, "⚔️ جنگجویان شب"),
    (2500, 3499, "🔮 اسرارآمیز"),
    (3500, 4999, "🦊 روباه‌ها"),
    (5000, 6499, "🐺 گرگینه‌ها"),
    (6500, 7999, "🩸 خون‌آشام‌ها"),
    (8000, 8999, "👑 پادشاهان شب"),
    (9000, 9499, "🔥 افسانه‌ای"),
    (9500, 9799, "⚡ جاودانگان"),
    (9800, 9999, "🌌 کیهانی"),
    (10000, 200000, "💎 نخبگان مافیا")
]

# ----------------- بروزرسانی لیگ -----------------
def update_league(user_id):
    coins = users[user_id]["coins"]
    for low, high, name in leagues:
        if low <= coins <= high:
            users[user_id]["league"] = name
            break

# ----------------- منوی اصلی -----------------
def show_main_menu(user_id):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("📜 پروفایل", "💰 سکه")
    markup.add("🎮 شروع بازی آنلاین", "🎮 بازی با مود")
    markup.add("🏰 کلن", "🤝 بازی با دوست")
    markup.add("📖 راهنما", "🏆 لیگ‌ها")
    markup.add("🛠️ پشتیبانی")
    bot.send_message(user_id, "منوی اصلی:", reply_markup=markup)

# ----------------- هندلر شروع -----------------
@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.from_user.id
    if user_id not in users:
        users[user_id] = {"name": None, "coins": 0, "league": "🎩 تازه‌کار", "server_id": None, "alive": True, "role": None}
        bot.send_message(user_id, "👋 خوش اومدی! لطفا نام خود را وارد کنید:")
        bot.register_next_step_handler(message, set_name)
    else:
        bot.send_message(user_id, "شما هم‌اکنون در بات حضور دارید.")
        show_main_menu(user_id)

def set_name(message):
    user_id = message.from_user.id
    users[user_id]["name"] = message.text.strip()
    bot.send_message(user_id, f"✅ نام شما {users[user_id]['name']} ثبت شد.")
    show_main_menu(user_id)

# ----------------- هندلر منو -----------------
@bot.message_handler(func=lambda m: True)
def menu_handler(message):
    user_id = message.from_user.id
    text = message.text

    if text == "📜 پروفایل":
        profile(user_id)
    elif text == "💰 سکه":
        coins_menu(user_id)
    elif text == "🎮 شروع بازی آنلاین":
        join_server(user_id)
    elif text == "🎮 بازی با مود":
        play_with_mode(user_id)
    elif text == "🏰 کلن":
        bot.send_message(user_id, "🏰 بخش کلن‌ها به زودی فعال می‌شود!")
    elif text == "🤝 بازی با دوست":
        play_with_friends(user_id)
    elif text == "📖 راهنما":
        help_menu(user_id)
    elif text == "🏆 لیگ‌ها":
        show_leagues(user_id)
    elif text == "🛠️ پشتیبانی":
        support(user_id)

# ----------------- callback ها -----------------
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    data = call.data
    user_id = call.message.chat.id
    if data == "change_name":
        bot.send_message(user_id, "✏️ نام جدید خود را وارد کنید:")
        bot.register_next_step_handler(call.message, set_name)
    elif data.startswith("buy_"):
        amount = int(data.split("_")[1])
        bot.send_message(user_id, f"🔗 لینک خرید {amount} سکه: https://example.com/pay?user={user_id}&coins={amount}")

# ----------------- پروفایل و سکه و سایر توابع -----------------
def profile(user_id):
    update_league(user_id)
    user = users[user_id]
    text = f"👤 نام: {user['name']}\n🥇 لیگ: {user['league']}\n💰 سکه: {user['coins']}"
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton("✏️ تغییر نام", callback_data="change_name"))
    bot.send_message(user_id, text, reply_markup=markup)

def coins_menu(user_id):
    markup = telebot.types.InlineKeyboardMarkup()
    options = [(100, "20تومن"), (200, "40تومن"), (300, "70تومن"), (500, "100تومن")]
    for amount, price in options:
        markup.add(telebot.types.InlineKeyboardButton(f"💳 خرید {amount} سکه ({price})", callback_data=f"buy_{amount}"))
    bot.send_message(user_id, "💰 خرید سکه:", reply_markup=markup)

def play_with_friends(user_id):
    link = f"https://t.me/YOUR_BOT_USERNAME?start=invite_{user_id}"
    bot.send_message(user_id, f"🔗 لینک دعوت برای دوستان:\n{link}")

def play_with_mode(user_id):
    if users[user_id]["coins"] < 50:
        bot.send_message(user_id, "⚠️ نیاز به 50 سکه برای بازی مود.")
        return
    users[user_id]["coins"] -= 50
    bot.send_message(user_id, "🔥 بازی مود شروع شد! (50 سکه کسر شد)")
    join_server(user_id)

def support(user_id):
    bot.send_message(user_id, f"🛠️ پشتیبانی: {SUPPORT_ID}")

def help_menu(user_id):
    text = (
        "📖 نقش‌ها:\n"
        "🧙‍♀️ ساحره: مرده‌ها را می‌بیند و خبر می‌دهد.\n"
        "💉 دکتر: هر شب یک نفر را نجات می‌دهد.\n"
        "🕵️ کارآگاه: نقش یک نفر را استعلام می‌کند.\n"
        "👑 شهردار: رأی اعدام را وتو می‌کند.\n"
        "🙂 شهروند ساده: فقط رأی می‌دهد.\n"
        "🔫 مافیا: مافیای ساده.\n"
        "🎩 پدرخوانده: رهبر تیم مافیا.\n"
        "💊 دکتر لکتر: مافیایی در تیم مافیا."
    )
    bot.send_message(user_id, text)

def show_leagues(user_id):
    text = "📊 لیگ‌ها:\n"
    for low, high, name in leagues:
        if high == 200000:
            text += f"{name} → {low}+\n"
        else:
            text += f"{name} → {low} تا {high}\n"
    bot.send_message(user_id, text)

# ----------------- سرور و بازی -----------------
def join_server(user_id):
    if users[user_id]["name"] is None:
        bot.send_message(user_id, "⚠️ لطفا نام وارد کنید.")
        return
    if users[user_id].get("server_id") is not None:
        bot.send_message(user_id, "⚠️ شما هم‌اکنون در بازی هستید.")
        return

    joined = False
    for server in servers:
        if len(server["players"]) < MAX_PLAYERS:
            server["players"].append(user_id)
            server.setdefault("votes", {})
            users[user_id]["server_id"] = server["id"]
            joined = True
            break
    if not joined:
        server_id = len(servers)
        servers.append({"id": server_id, "players": [user_id], "status": "waiting", "votes": {}})
        users[user_id]["server_id"] = server_id

    server = next(s for s in servers if s["id"] == users[user_id]["server_id"])
    bot.send_message(user_id, f"✅ شما به بازی پیوستید! بازیکنان حاضر: {', '.join(users[uid]['name'] for uid in server['players'])}")

    if len(server["players"]) == MAX_PLAYERS:
        start_game(server["id"])

def start_game(server_id):
    server = next(s for s in servers if s["id"] == server_id)
    players = server["players"]
    random.shuffle(players)
    assigned_roles = random.sample(roles, len(players))
    for i, uid in enumerate(players):
        users[uid]["role"] = assigned_roles[i]
        users[uid]["alive"] = True
        bot.send_message(uid, f"🎭 نقش شما: {assigned_roles[i]}")

    for uid in players:
        bot.send_message(uid, "🌙 شب آغاز شد! ۳۰ ثانیه فرصت دارید عمل کنید.")
    threading.Timer(30, start_day, args=[server_id]).start()

def start_day(server_id):
    server = next(s for s in servers if s["id"] == server_id)
    players = [uid for uid in server["players"] if users[uid]["alive"]]
    for uid in players:
        bot.send_message(uid, "☀️ روز شد! ۴۰ ثانیه فرصت دارید رأی دهید.")
    threading.Timer(40, voting_result, args=[server_id]).start()

def voting_result(server_id):
    server = next(s for s in servers if s["id"] == server_id)
    vote_count = {}
    for voter, target in server["votes"].items():
        vote_count[target] = vote_count.get(target, 0) + 1

    if vote_count:
        executed = max(vote_count, key=vote_count.get)
        users[executed]["alive"] = False
        for uid in server["players"]:
            bot.send_message(uid, f"⚖️ {users[executed]['name']} اعدام شد!")

    for uid in server["players"]:
        users[uid]["server_id"] = None
    server["players"] = []
    server["votes"] = {}
    server["status"] = "waiting"

bot.polling(none_stop=True)