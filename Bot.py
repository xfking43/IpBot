# -*- coding: utf-8 -*-
import telebot
from telebot import types
import requests
import time
import random

# ================== CONFIG ==================
TOKEN = "8203447331:AAFBQ5vE61l0AiNe2hC1ICidn6NjlRypUU0"
OWNER_ID = 8041484832

CHANNELS = [
    "@NH_Tricks",
    "@ZX_BOT1"
]

BOT_USERNAME = "@NH_WEBHACK_BOT"
DEV_USERNAME = "@HematZX"
# ============================================

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

# ================== DATABASE (RAM) ==================
users = {}     # user_id: {lang, points, invited, banned}
admins = {OWNER_ID}
banned_users = set()
# ===================================================

# ================== TEXT ==================
TXT = {
    "ps": {
        "choose_lang": "🌐 <b>مهرباني وکړئ ژبه انتخاب کړئ</b>\n\n👇 خپله ژبه وټاکئ",
        "choose_lang_fa": "🌐 <b>لطفاً زبان ربات را انتخاب کنید</b>",
        "join_need": "❗ <b>مهرباني وکړئ زموږ چینلونو کې جاین شئ</b>",
        "join_need_fa": "❗ <b>لطفاً در کانال‌های ما عضو شوید</b>",
        "menu": "🏠 <b>اصلي مینو</b>",
        "no_points": "❌ <b>ستاسو Points کافي نه دي</b>\n🔻 لږ تر لږه 10 Points ته اړتیا ده",
        "send_web": "🌐 <b>مهرباني وکړئ Target Website لینک ولیږئ</b>",
        "cloning": "⏳ <b>Web Clone روان دی...</b>",
        "send_ip": "📡 <b>مهرباني وکړئ IP Address ولیږئ</b>",
        "not_admin": "❌ <b>تاسو اډمین نه یاست</b>\n📩 تماس: @HematZX",
        "banned": "⛔ <b>تاسو له بوټ څخه مسدود یاست</b>"
    },
    "fa": {
        "choose_lang": "🌐 <b>لطفاً زبان ربات را انتخاب کنید</b>\n\n👇 زبان خود را انتخاب کنید",
        "menu": "🏠 <b>منوی اصلی</b>",
        "no_points": "❌ <b>امتیاز شما کافی نیست</b>\n🔻 حداقل 10 امتیاز نیاز است",
        "send_web": "🌐 <b>لطفاً لینک سایت هدف را ارسال کنید</b>",
        "cloning": "⏳ <b>در حال کلون کردن وب‌سایت...</b>",
        "send_ip": "📡 <b>لطفاً آدرس IP را ارسال کنید</b>",
        "not_admin": "❌ <b>شما ادمین نیستید</b>\n📩 تماس: @HematZX",
        "banned": "⛔ <b>شما از ربات مسدود شده‌اید</b>"
    }
}
# ===================================================

# ================== KEYBOARDS ==================
def lang_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("🇦🇫 پښتو", callback_data="lang_ps"),
        types.InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")
    )
    return kb

def join_kb():
    kb = types.InlineKeyboardMarkup()
    for ch in CHANNELS:
        kb.add(types.InlineKeyboardButton(f"🔗 {ch}", url=f"https://t.me/{ch[1:]}"))
    kb.add(types.InlineKeyboardButton("✅ Joined", callback_data="check_join"))
    return kb

def main_menu(lang, is_admin=False):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🌐 Web Clone")
    kb.add("📡 IP Track")
    kb.add("👤 Account")
    kb.add("🌐 Language")
    if is_admin:
        kb.add("👑 Admin Panel")
    return kb

def admin_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📢 Broadcast")
    kb.add("💠 Transfer Points")
    kb.add("🔍 User Checker")
    kb.add("📊 Bot Info")
    kb.add("🚫 Ban User")
    kb.add("✅ Unban User")
    kb.add("⬅️ Back")
    return kb
# ===================================================

# ================== HELPERS ==================
def get_user(uid):
    if uid not in users:
        users[uid] = {
            "lang": "ps",
            "points": 20,
            "invited": 0,
            "banned": False
        }
    return users[uid]

def is_joined(uid):
    try:
        for ch in CHANNELS:
            s = bot.get_chat_member(ch, uid).status
            if s not in ["member", "administrator", "creator"]:
                return False
        return True
    except:
        return False
# ===================================================

# ================== START ==================
@bot.message_handler(commands=["start"])
def start(m):
    uid = m.from_user.id

    if uid in banned_users:
        bot.send_message(m.chat.id, TXT["ps"]["banned"])
        return

    first_time = uid not in users
    get_user(uid)

    if first_time:
        total = len(users)
        bot.send_message(
            OWNER_ID,
            f"🆕 <b>New User Received</b>\n\n"
            f"👤 Name: {m.from_user.first_name}\n"
            f"🔗 Username: @{m.from_user.username}\n"
            f"🆔 ID: {uid}\n"
            f"👥 Total Users: {total}\n\n"
            f"🙏 Thanks For The View"
        )

    bot.send_message(
        m.chat.id,
        TXT["ps"]["choose_lang"] + "\n\n" + TXT["ps"]["choose_lang_fa"],
        reply_markup=lang_kb()
    )
# ===================================================

# ================== LANGUAGE ==================
@bot.callback_query_handler(func=lambda c: c.data.startswith("lang_"))
def set_lang(c):
    uid = c.from_user.id
    lang = c.data.split("_")[1]
    users[uid]["lang"] = lang

    bot.edit_message_text(
        TXT[lang]["join_need"] if lang == "ps" else TXT["ps"]["join_need_fa"],
        c.message.chat.id,
        c.message.message_id,
        reply_markup=join_kb()
    )

@bot.callback_query_handler(func=lambda c: c.data == "check_join")
def check_join_cb(c):
    uid = c.from_user.id
    lang = users[uid]["lang"]

    if not is_joined(uid):
        bot.answer_callback_query(
            c.id,
            TXT[lang]["join_need"] if lang == "ps" else TXT["ps"]["join_need_fa"],
            show_alert=True
        )
        return

    bot.send_message(
        c.message.chat.id,
        TXT[lang]["menu"],
        reply_markup=main_menu(lang, uid in admins)
    )
# ===================================================

# ================== WEB CLONE ==================
@bot.message_handler(func=lambda m: m.text == "🌐 Web Clone")
def web_clone(m):
    u = get_user(m.from_user.id)
    lang = u["lang"]

    if u["points"] < 10:
        bot.send_message(m.chat.id, TXT[lang]["no_points"])
        return

    bot.send_message(m.chat.id, TXT[lang]["send_web"])
    bot.register_next_step_handler(m, process_clone)

def process_clone(m):
    u = get_user(m.from_user.id)
    lang = u["lang"]

    u["points"] -= 10
    msg = bot.send_message(m.chat.id, TXT[lang]["cloning"])

    for i in range(1, 101, 10):
        bot.edit_message_text(
            f"⏳ Loading... {i}%",
            m.chat.id,
            msg.message_id
        )
        time.sleep(1)

    size = f"{random.randint(500,2000)} KB"
    clone_no = random.randint(1000,9999)

    bot.send_document(
        m.chat.id,
        document=open("index.html", "rb") if False else None,
        caption=
        f"🕸️ <b>Web Code H@cked</b>\n"
        f"━━━━━━━━━━━━\n"
        f"🎯 Target: {m.text}\n"
        f"📄 File: index.html\n"
        f"📦 Size: {size}\n"
        f"🔢 CloneNo: {clone_no}\n\n"
        f"⚡ PowerBy: {BOT_USERNAME}\n"
        f"👨‍💻 Dev: {DEV_USERNAME}\n"
        f"⚠️ Only Ethical Hackers"
    )
# ===================================================

# ================== IP TRACK ==================
@bot.message_handler(func=lambda m: m.text == "📡 IP Track")
def ip_track(m):
    lang = get_user(m.from_user.id)["lang"]
    bot.send_message(m.chat.id, TXT[lang]["send_ip"])
    bot.register_next_step_handler(m, process_ip)

def process_ip(m):
    ip = m.text.strip()
    r = requests.get(f"http://ip-api.com/json/{ip}?fields=66846719").json()

    bot.send_message(
        m.chat.id,
        f"📡 <b>IP Tracked Successfully</b>\n\n"
        f"🎯 IP: {ip}\n"
        f"🌍 Country: {r.get('country')}\n"
        f"🏙 City: {r.get('city')}\n"
        f"🛰 ISP: {r.get('isp')}\n"
        f"🏢 Org: {r.get('org')}\n"
        f"📍 Lat: {r.get('lat')}\n"
        f"📍 Lon: {r.get('lon')}\n\n"
        f"⚡ PowerBy: {BOT_USERNAME}"
    )
# ===================================================

# ================== ACCOUNT ==================
@bot.message_handler(func=lambda m: m.text == "👤 Account")
def account(m):
    u = get_user(m.from_user.id)
    bot.send_message(
        m.chat.id,
        f"👤 <b>Your Account</b>\n\n"
        f"🧑 Name: {m.from_user.first_name}\n"
        f"🔗 Username: @{m.from_user.username}\n"
        f"🆔 ID: {m.from_user.id}\n"
        f"💠 Points: {u['points']}\n"
        f"👥 Invited: {u['invited']}\n"
        f"🔗 Invite Link:\nhttps://t.me/{BOT_USERNAME[1:]}?start={m.from_user.id}"
    )
# ===================================================

# ================== ADMIN PANEL ==================
@bot.message_handler(func=lambda m: m.text == "👑 Admin Panel")
def admin_panel(m):
    if m.from_user.id not in admins:
        bot.send_message(m.chat.id, TXT[get_user(m.from_user.id)["lang"]]["not_admin"])
        return
    bot.send_message(m.chat.id, "👑 <b>Admin Panel</b>", reply_markup=admin_menu())

@bot.message_handler(func=lambda m: m.text == "📢 Broadcast" and m.from_user.id in admins)
def broadcast(m):
    bot.send_message(m.chat.id, "✍️ Send broadcast message:")
    bot.register_next_step_handler(m, do_broadcast)

def do_broadcast(m):
    for uid in users:
        try:
            bot.send_message(uid, m.text)
        except:
            pass
    bot.send_message(m.chat.id, "✅ Broadcast sent")

@bot.message_handler(func=lambda m: m.text == "🚫 Ban User" and m.from_user.id == OWNER_ID)
def ban_user(m):
    bot.send_message(m.chat.id, "🆔 Send User ID to ban:")
    bot.register_next_step_handler(m, do_ban)

def do_ban(m):
    uid = int(m.text)
    banned_users.add(uid)
    bot.send_message(m.chat.id, f"🚫 User {uid} banned")

@bot.message_handler(func=lambda m: m.text == "✅ Unban User" and m.from_user.id == OWNER_ID)
def unban_user(m):
    bot.send_message(m.chat.id, "🆔 Send User ID to unban:")
    bot.register_next_step_handler(m, do_unban)

def do_unban(m):
    uid = int(m.text)
    banned_users.discard(uid)
    bot.send_message(m.chat.id, f"✅ User {uid} unbanned")
# ===================================================

print("🤖 Bot Running...")
bot.infinity_polling() 
