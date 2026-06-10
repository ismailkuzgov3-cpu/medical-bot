import telebot
import sqlite3
import datetime
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

TOKEN = '8253964019:AAGoPXrN3B25utevENJEFvdwkCM5pDzf16A'
bot = telebot.TeleBot(TOKEN)

conn = sqlite3.connect('bot.db', check_same_thread=False)
cur = conn.cursor()

cur.execute('''
CREATE TABLE IF NOT EXISTS daily (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uid INTEGER,
    data TEXT,
    mood INTEGER,
    work REAL,
    sleep REAL,
    comm TEXT
)
''')
conn.commit()

stat = {}

def menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton('ди добавить дел'))
    kb.add(KeyboardButton('статистика'), KeyboardButton('история'))
    kb.add(KeyboardButton('очистить'))
    return kb

@bot.message_handler(commands=['start'])
def start(m):
    bot.send_message(m.chat.id, 'привет', reply_markup=menu())

@bot.message_handler(func=lambda m: m.text.lower() == 'ди добавить дел' or m.text == 'ди добавить дел')
def add1(m):
    stat[m.chat.id] = {}
    bot.send_message(m.chat.id, 'старый настроений от 1 до 5 фий хьа')
    bot.register_next_step_handler(m, add2)

def add2(m):
    try:
        stat[m.chat.id]['mood'] = int(m.text)
        bot.send_message(m.chat.id, 'мел сахьта дийшад а')
        bot.register_next_step_handler(m, add3)
    except:
        bot.send_message(m.chat.id, 'висараж яз е воакх саг')
        bot.register_next_step_handler(m, add2)

def add3(m):
    try:
        stat[m.chat.id]['work'] = float(m.text)
        bot.send_message(m.chat.id, 'н1аб мел яй а')
        bot.register_next_step_handler(m, add4)
    except:
        bot.send_message(m.chat.id, 'висараж яз е воакх саг')
        bot.register_next_step_handler(m, add3)

def add4(m):
    try:
        stat[m.chat.id]['sleep'] = float(m.text)
        bot.send_message(m.chat.id, 'комент яз е или "нет" ал')
        bot.register_next_step_handler(m, save)
    except:
        bot.send_message(m.chat.id, 'висараж яз е воакх саг')
        bot.register_next_step_handler(m, add4)

def save(m):
    comm = None if m.text == 'нет' else m.text
    now = str(datetime.date.today())
    uid = m.chat.id
    cur.execute('INSERT INTO daily (uid, data, mood, work, sleep, comm) VALUES (?, ?, ?, ?, ?, ?)',
                (uid, now, stat[uid]['mood'], stat[uid]['work'], stat[uid]['sleep'], comm))
    conn.commit()
    bot.send_message(uid, 'д1аяз дер', reply_markup=menu())
    del stat[uid]

@bot.message_handler(func=lambda m: m.text.lower() == 'статистика')
def stats(m):
    uid = m.chat.id
    cur.execute("SELECT mood, work, sleep FROM daily WHERE uid=? ORDER BY id DESC LIMIT 7", (uid,))
    rows = cur.fetchall()
    if not rows:
        bot.send_message(uid, 'данныж дац')
        return
    s = 'последний к1ер:\n'
    total_mood = 0
    total_sleep = 0
    for r in rows:
        s += f'настроений {r[0]} дешар {r[1]}ч н1аб {r[2]}ч\n'
        total_mood += r[0]
        total_sleep += r[2]
    avg_mood = total_mood / len(rows)
    avg_sleep = total_sleep / len(rows)
    s += f'\nюкъер настроений {avg_mood:.1f}'
    if avg_sleep > 7:
        s += '\nн1аб дик ю'
    else:
        s += '\nн1аб к1еззиг ю, пабга дукх ловз'
    bot.send_message(uid, s)

@bot.message_handler(func=lambda m: m.text.lower() == 'история')
def history(m):
    uid = m.chat.id
    cur.execute("SELECT data, mood, work, sleep, comm FROM daily WHERE uid=? ORDER BY id DESC LIMIT 10", (uid,))
    rows = cur.fetchall()
    if not rows:
        bot.send_message(uid, 'запись яц')
        return
    txt = ''
    for r in rows:
        txt += f'{r[0]} | настр:{r[1]} дешар:{r[2]} н1аб:{r[3]}'
        if r[4]:
            txt += f' | {r[4]}'
        txt += '\n'
    
    if txt == '':
        bot.send_message(uid, 'запись яц')
    else:
        bot.send_message(uid, txt[:4000])

@bot.message_handler(func=lambda m: m.text.lower() == 'очистить')
def clear(m):
    uid = m.chat.id
    cur.execute('DELETE FROM daily WHERE uid=?', (uid,))
    conn.commit()
    bot.send_message(uid, 'дерриг д1адякхар', reply_markup=menu())

if __name__ == '__main__':
    print('машен лот яй')
    bot.polling()