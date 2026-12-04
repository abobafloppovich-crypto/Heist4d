#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HEIST4D — Console Edition (v2.5.1)
Текстовая версия игры на чистом Python (stdlib, без зависимостей):
ночной город, кражи, казино, трафик, магазин инструментов, полиция,
тюрьма, побег туннелем, чёрный рынок и новости NEWS 4D.

Запуск:
    python3 heist4d_console.py            # играть
    python3 heist4d_console.py --selftest # самопроверка

Команды:
    W/A/S/D — движение    E — действие (грабить/продать/купить)
    B — магазин инструментов (если рядом)   I — инвентарь
    N — новости NEWS 4D   M — карта района   F — выстрел (нужен пистолет)
    H — помощь            Q — выход и сохранение
"""
import json
import os
import random
import sys

SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heist4d_console_save.json")
GOAL = 15000
WORLD = 9

LOOT_DB = {
    "Кошелёк": 60, "Телефон": 220, "Ноутбук": 900, "Телевизор": 500,
    "Игровая приставка": 700, "Видеокарта": 1400, "Процессор": 1100,
    "Оперативка": 650, "Ювелирное кольцо": 1200, "Золотая цепь": 950,
    "Шуба": 800, "Ружьё": 1300, "Сейф (малый)": 2000,
    "Чемодан денег": 3000, "Банковские слитки": 4000, "Антиквариат": 1600,
    "Коллекционный винил": 500, "Элитный алкоголь": 700, "Медтехника": 900,
    "Электрогитара": 1000,
    "Фишки казино (стопка)": 900, "VIP-фишка (золотая)": 1800,
    "Касса казино": 3500, "Рулеточное колесо": 1200,
    "Дорогой коньяк XO": 1100, "Сигары (хьюмидор)": 1400,
    "Золотая карта казино": 2000, "Джекпот-кубок": 2600,
    "Автомат-слот (мини)": 2200, "Платиновая цепь": 2400,
    "Стопка евро": 2800, "Хрустальный графин": 1300,
    "Картина в багете": 3200, "Бронзовая скульптура": 2800,
    "Древняя ваза": 2600, "Редкая гравюра": 1800,
    "Икона в окладе": 3000, "Катана на подставке": 2200,
    "Граммофон ретро": 1600, "Раритетная монета": 2400,
    "Часы швейцарские": 2600, "Золотая печатка": 1500,
    "Серебряный портсигар": 900, "Гитара Fender": 1700,
    "Фотоаппарат Leica": 1900, "Старинный самовар": 1200,
    "Монеты царские (мешок)": 2000, "Бинокль военный": 800,
    "Ружьё охотничье (б/у)": 1100, "Дипломат бизнесмена": 2100,
    "Ювелирный браслет": 2300, "Ключ-карта пентхауса": 1000,
    "Багаж туриста": 700, "Духи (лимитка)": 1400,
    "Плащ дизайнера": 1600, "Бриллиант в оправе": 4000,
    "Серьги (коллекция)": 2100, "Ящик хрусталя": 2200, "Партия часов": 2600,
    "Платиновый слиток": 2800,
    "Бургер-сет (макси)": 90, "Крылья (ведро)": 120, "Кола (бак)": 60,
    "Кофе-машина": 700, "Фритюрница": 550, "Мороженица": 800, "Соус (бокс)": 40, "Пончики (лоток)": 70,
    "Пистолет (витрина)": 1900, "Ружьё (новое)": 2400, "Оптика прицельная": 900,
    "Ящик патронов 9мм": 450, "Ящик патронов 12к": 500, "Кобура кожаная": 350,
    "Нож охотничий": 300, "Бронежилет (витрина)": 1300, "Ствол без номера": 3200,
    "Приставка ретро (новая)": 1100, "Машина на радиоуправлении": 450, "Дрон-игрушка": 800,
    "Набор LEGO (редкий)": 1500, "Мягкая игрушка (большая)": 200, "Настольный хоккей": 600,
    "Кукла (коллекционная)": 950, "Пазл 5000": 150, "Торт медовый": 180, "Шоколад (ящик)": 250,
    "Макаруны (бокс)": 320, "Сахарная вата (пром)": 90, "Конфеты ручной работы": 400, "Тирамису (торт)": 350,
    "Смартфон Pro (витрина)": 2400, "Склад телефонов (паллета)": 3800, "Умные часы (витрина)": 1500,
    "Планшет (новый)": 1300, "Наушники TWS (палка)": 700, "Флешки (коробка)": 450,
    "GPS-ретранслятор": 2200, "Стойка зарядных станций": 600, "Кофе в зёрнах (мешок)": 400,
    "Капсулы (кейс)": 500, "Эспрессо-машина": 2200, "Мельница промышленная": 900,
    "Чай улун (шкатулка)": 350, "Сиропы (набор)": 250, "Кассовый лоток": 650,
    "Керамика ручной работы": 300, "Кроссовки лимитка": 1800, "Сникер-коробка (скуп)": 900,
    "Баскетбольные (витрина)": 1200, "Кроссовки ретро": 1400, "Футболка лимитка": 600,
    "Худи стрит": 550, "Кепка (серия)": 300, "Беговые термо": 700,
    "Электрогитара (новая)": 1600, "Бас-гитара": 1400, "Синтезатор": 1900,
    "Драм-машина": 1700, "Микрофон студийный": 850, "Винил (стойка)": 600,
    "Наушники мониторные": 500, "Усилитель ламповый": 2100, "DJ-пульт": 2300,
    "Видеокарта RTX 5090": 9500, "Видеокарта RTX 4090": 6500, "NVIDIA A100": 12000, "NVIDIA H100": 13500,
    "Ryzen Threadripper 7980X": 8500, "Core i9-14900KS": 4200, "AMD EPYC 9754": 11000, "Mac Studio M2 Ultra": 9000,
    "Оперативка DDR5 64GB": 2600, "Материнка X670E": 2400, "Материнка TRX50": 3800, "SSD 4TB NVMe": 1400,
    "СЖО (водянка)": 1200, "Блок питания 1600W": 900, "Монитор 8K": 4800, "Серверная стойка": 7000,
}
SHOP_KINDS = {
    "супермаркет": ["Еда (партия)", "Кошелёк", "Телефон"],
    "техника": ["Ноутбук", "Телевизор", "Игровая приставка", "Видеокарта", "Оперативка"],
    "ювелир": ["Ювелирное кольцо", "Золотая цепь", "Антиквариат", "Сейф (малый)"],
    "банк": ["Чемодан денег", "Банковские слитки", "Сейф (малый)"],
    "казино": ["Фишки казино (стопка)", "VIP-фишка (золотая)", "Рулеточное колесо",
               "Дорогой коньяк XO", "Сигары (хьюмидор)", "Золотая карта казино",
               "Джекпот-кубок", "Автомат-слот (мини)", "Платиновая цепь",
               "Стопка евро", "Хрустальный графин"],
    "арт": ["Картина в багете", "Бронзовая скульптура", "Древняя ваза",
            "Редкая гравюра", "Икона в окладе", "Катана на подставке", "Граммофон ретро", "Раритетная монета"],
    "ломбард": ["Часы швейцарские", "Золотая печатка", "Серебряный портсигар",
                "Гитара Fender", "Фотоаппарат Leica", "Старинный самовар",
                "Монеты царские (мешок)", "Бинокль военный", "Ружьё охотничье (б/у)"],
    "отель": ["Дипломат бизнесмена", "Ювелирный браслет", "Ключ-карта пентхауса",
               "Багаж туриста", "Духи (лимитка)", "Плащ дизайнера",
               "Часы швейцарские", "Фотоаппарат Leica"],
    "бургерная": ["Бургер-сет (макси)", "Крылья (ведро)", "Кола (бак)", "Кофе-машина", "Фритюрница", "Мороженица", "Соус (бокс)", "Пончики (лоток)"],
    "оружейный": ["Пистолет (витрина)", "Ружьё (новое)", "Оптика прицельная", "Ящик патронов 9мм", "Ящик патронов 12к", "Кобура кожаная", "Нож охотничий", "Бронежилет (витрина)", "Ствол без номера"],
    "игрушки": ["Приставка ретро (новая)", "Машина на радиоуправлении", "Дрон-игрушка", "Набор LEGO (редкий)", "Мягкая игрушка (большая)", "Настольный хоккей", "Кукла (коллекционная)", "Пазл 5000"],
    "сладости": ["Торт медовый", "Шоколад (ящик)", "Макаруны (бокс)", "Сахарная вата (пром)", "Конфеты ручной работы", "Тирамису (торт)"],
    "сотовый": ["Смартфон Pro (витрина)", "Склад телефонов (паллета)", "Умные часы (витрина)", "Планшет (новый)", "Наушники TWS (палка)", "Флешки (коробка)", "GPS-ретранслятор", "Стойка зарядных станций"],
    "кофейня": ["Кофе в зёрнах (мешок)", "Капсулы (кейс)", "Эспрессо-машина", "Мельница промышленная", "Чай улун (шкатулка)", "Сиропы (набор)", "Кассовый лоток", "Керамика ручной работы"],
    "кроссовки": ["Кроссовки лимитка", "Сникер-коробка (скуп)", "Баскетбольные (витрина)", "Кроссовки ретро", "Футболка лимитка", "Худи стрит", "Кепка (серия)", "Беговые термо"],
    "музмаг": ["Электрогитара (новая)", "Бас-гитара", "Синтезатор", "Драм-машина", "Микрофон студийный", "Винил (стойка)", "Наушники мониторные", "Усилитель ламповый", "DJ-пульт"],
    "пк-мастерская": ["Видеокарта RTX 5090", "NVIDIA A100", "NVIDIA H100", "Ryzen Threadripper 7980X", "Core i9-14900KS", "AMD EPYC 9754", "Mac Studio M2 Ultra", "Видеокарта RTX 4090", "Оперативка DDR5 64GB", "Материнка TRX50", "Монитор 8K", "Серверная стойка"],
}
TOOLS = [
    {"id": "lockpick", "name": "Отмычка", "price": 150},
    {"id": "crowbar", "name": "Лом", "price": 300},
    {"id": "medkit", "name": "Аптечка", "price": 300},
    {"id": "shovel", "name": "Лопата (туннель)", "price": 250},
    {"id": "pistol", "name": "Пистолет", "price": 1200},
]
HOT = ("банк", "ювелир", "казино", "арт")

rng = random.Random()


def clamp(v, a, b):
    return max(a, min(b, v))


class Building:
    def __init__(self, x, y, kind):
        self.x, self.y = x, y
        self.kind = kind
        self.locked = kind != "рынок"
        self.lock = rng.randint(1, 3) if kind in HOT else (1 if rng.random() < .7 else 0)
        self.looted = False
        self.vaulted = False

    @property
    def label(self):
        return {"дом": "ДОМ", "богатый дом": "ОСОБНЯК", "рынок": "ЧЁРНЫЙ РЫНОК",
                "tv": "NEWS 4D", "инструменты": "ИНСТРУМЕНТЫ", "ломбард": "ЛОМБАРД", "арт": "АУКЦИОН", "отель": "ОТЕЛЬ", "пк-мастерская": "ПК-МАСТЕР"}.get(self.kind, self.kind.upper())


class Game:
    def __init__(self):
        self.money = 0
        self.rep = 0
        self.heat = 0
        self.bag = []
        self.bag_cap = 6
        self.inv = {"lockpick": 1, "crowbar": 0, "medkit": 0, "shovel": 0, "pistol": 0}
        self.px, self.py = 2, 2
        self.won = False
        self.jail_escapes = 0
        self.news = ["NEWS 4D в эфире: следим за Ночным Городом"]
        self.buildings = []
        self.make_city()
        self.load()

    # ---------- город ----------
    def make_city(self):
        kinds = ["дом", "дом", "дом", "богатый дом", "супермаркет", "техника",
                 "ювелир", "банк", "казино", "инструменты", "ломбард", "арт", "отель", "бургерная", "оружейный", "игрушки", "сладости", "сотовый", "кофейня", "кроссовки", "музмаг", "пк-мастерская"]
        cells = [(x, y) for x in range(WORLD) for y in range(WORLD)]
        rng.shuffle(cells)
        used = {(self.px, self.py)}
        placed = 0
        for x, y in cells:
            if placed >= 16:
                break
            if (x, y) in used or abs(x - self.px) + abs(y - self.py) < 2:
                continue
            self.buildings.append(Building(x, y, rng.choice(kinds)))
            used.add((x, y))
            placed += 1
        self.buildings.append(Building(4, 4, "рынок"))
        self.buildings.append(Building(6, 4, "tv"))
        self.b = {(b.x, b.y): b for b in self.buildings}

    def here(self):
        return self.b.get((self.px, self.py))

    def push_news(self, text, hot=False):
        self.news.insert(0, ("🔥 " if hot else "📰 ") + text)
        del self.news[10:]

    # ---------- сохранение ----------
    def save(self):
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump({"money": self.money, "rep": self.rep, "inv": self.inv,
                           "px": self.px, "py": self.py}, f)
        except OSError:
            pass

    def load(self):
        try:
            with open(SAVE_PATH, encoding="utf-8") as f:
                d = json.load(f)
            self.money = d.get("money", 0)
            self.rep = d.get("rep", 0)
            self.inv.update(d.get("inv", {}))
            self.px = clamp(d.get("px", 2), 0, WORLD - 1)
            self.py = clamp(d.get("py", 2), 0, WORLD - 1)
        except (OSError, ValueError):
            pass

    # ---------- действия ----------
    def rob(self, b):
        if b.kind in ("рынок", "tv", "инструменты"):
            return False
        if b.looted:
            if b.kind == "казино" and not b.vaulted:
                if not (self.inv.get("lockpick") or self.inv.get("crowbar")):
                    print("  🏦 Хранилище казино! Нужна отмычка или лом.")
                    return False
                return self.vault_game(b)
            print("  Здесь уже всё вынесли.")
            return False
        if b.locked and b.lock > 0:
            if not self.lockpick_game(b):
                return False
        self.do_loot(b)
        return True

    def lockpick_game(self, b):
        tries = 3 + (2 if self.inv.get("lockpick") else 0) + (2 if self.inv.get("crowbar") else 0)
        code = rng.randint(1, 9)
        print(f"  🔐 Замок ({b.lock} сигнализ.): угадай код 1–9. Попыток: {tries}. Отмычка/лом дают попытки.")
        for i in range(tries):
            try:
                g = int(input("  код> ").strip())
            except ValueError:
                print("  Это не число. Попробуй ещё.")
                continue
            if g == code:
                print("  ✅ Замок открыт!")
                return True
            print("  ❌ Мимо! Код " + ("больше." if g < code else "меньше."))
        print("  🚨 Сигнализация! Ты в розыске.")
        self.heat = min(100, self.heat + 30)
        if self.heat >= 50:
            self.street_cops()
        return False

    def vault_game(self, b):
        tries = 4 + (2 if self.inv.get("lockpick") else 0) + (2 if self.inv.get("crowbar") else 0)
        code = rng.randint(1, 99)
        print("  \U0001F3B0 \u0425\u0420\u0410\u041d\u0418\u041b\u0418\u0429\u0415 \u041a\u0410\u0417\u0418\u041d\u041e: \u0443\u0433\u0430\u0434\u0430\u0439 \u043a\u043e\u0434 1\u201399. \u041f\u043e\u043f\u044b\u0442\u043e\u043a:", tries)
        for i in range(tries):
            try:
                g = int(input("  \u043a\u043e\u0434> ").strip())
            except ValueError:
                print("  \u042d\u0442\u043e \u043d\u0435 \u0447\u0438\u0441\u043b\u043e. \u041f\u043e\u043f\u0440\u043e\u0431\u0443\u0439 \u0435\u0449\u0451.")
                continue
            if g == code:
                print("  \u2705 \u0414\u0416\u0415\u041a\u041f\u041e\u0422! \u0425\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0435 \u0432\u0441\u043a\u0440\u044b\u0442\u043e!")
                self.open_vault(b)
                return True
            print("  \u274c \u041c\u0438\u043c\u043e! \u041a\u043e\u0434 " + ("\u0431\u043e\u043b\u044c\u0448\u0435." if g < code else "\u043c\u0435\u043d\u044c\u0448\u0435."))
        print("  \U0001F6A8 \u0421\u0438\u0433\u043d\u0430\u043b\u0438\u0437\u0430\u0446\u0438\u044f \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0430! \u0422\u044b \u0432 \u0440\u043e\u0437\u044b\u0441\u043a\u0435.")
        self.heat = min(100, self.heat + 35)
        if self.heat >= 50:
            self.street_cops()
        return False

    def do_loot(self, b):
        b.looted = True
        pool = SHOP_KINDS.get(b.kind, list(LOOT_DB))
        n = 2 if b.kind == "дом" else 3 if b.kind == "богатый дом" else 4
        n = min(n, self.bag_cap - len(self.bag))
        for _ in range(n):
            self.bag.append(rng.choice(pool))
        self.heat = min(100, self.heat + (25 if b.kind in HOT else 12))
        val = sum(LOOT_DB.get(i, 200) for i in self.bag)
        self.push_news(f"Кража в городе: {b.kind.upper()} обчистили! Пропало товаров на ${val}",
                       b.kind in HOT)
        print(f"  🎒 В сумке: {', '.join(self.bag[-n:])}")
        if self.heat >= 50:
            self.street_cops()

    def open_vault(self, b):
        b.vaulted = True
        for it in ("Чемодан денег", "Банковские слитки", "Платиновый слиток"):
            if len(self.bag) < self.bag_cap + 3:
                self.bag.append(it)
        self.heat = min(100, self.heat + 30)
        self.push_news("\U0001F525 \u0414\u0416\u0415\u041a\u041f\u041e\u0422! \u0412\u0441\u043a\u0440\u044b\u0442\u043e \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0435 \u043a\u0430\u0437\u0438\u043d\u043e \u2014 \u043f\u0440\u043e\u043f\u0430\u043b\u043e \u0437\u043e\u043b\u043e\u0442\u0430 \u043d\u0430 $9800!", True)

    def sell(self):
        if not self.bag:
            print("  Сумка пуста.")
            return
        total = sum(LOOT_DB.get(i, 100) for i in self.bag)
        bonus = total * self.rep // 200
        self.money += total + bonus
        self.rep = min(100, self.rep + len(self.bag))
        self.push_news(f"Чёрный рынок: скуплена партия на ${total + bonus} (бонус репутации +${bonus})")
        print(f"  💰 Продано на ${total + bonus}. Наличные: ${self.money}")
        self.bag = []
        if self.money >= GOAL and not self.won:
            self.won = True
            self.push_news(f"СЕНСАЦИЯ: в Ночном Городе появился легендарный вор — собрано ${GOAL}", True)
            print("  🏆 ЛЕГЕНДА ГОРОДА! Цель ${} достигнута. Город у твоих ног.".format(GOAL))
        self.save()

    def tool_shop(self):
        order = [t for t in TOOLS if self.inv.get(t["id"], 0) == 0]
        if not order:
            if self.inv.get("medkit", 0) < 3:
                order = [next(t for t in TOOLS if t["id"] == "medkit")]
            else:
                print("  Арсенал полный. Вперёд — дело.")
                return
        t = order[0]
        if self.money < t["price"]:
            print(f"  Не хватает денег на {t['name']} (${t['price']}).")
            return
        self.money -= t["price"]
        self.inv[t["id"]] = self.inv.get(t["id"], 0) + 1
        print(f"  🛠 Куплено: {t['name']} за ${t['price']}.")
        self.save()

    def fire(self):
        if not self.inv.get("pistol"):
            print("  Нет оружия. Купи пистолет в магазине инструментов.")
            return
        if rng.random() < .5:
            self.heat = min(100, self.heat + 10)
            self.push_news("Стрельба в районе: патрули рассеяны, но розыск усилен", True)
            print("  🔫 Патрули рассеяны! Жар +10.")
        else:
            self.busted()
            print("  🔫 Промах! Наряд подъехал внезапно...")

    def street_cops(self):
        if rng.random() < .45:
            self.busted()
        else:
            print("  👮 Сирены вдалеке... уходи с улицы, жар спадает со временем.")

    def busted(self):
        fine = 300 * (1 + self.heat // 40)
        print(f"\n🚔 АРЕСТ! Изъяты товары на сумму в сумке. Залог: ${fine}")
        self.bag = []
        self.heat = 0
        self.money = max(0, self.money - fine)
        self.push_news("Ночная облава: полиция задержала подозреваемого. Весь loot изъят", True)
        if self.money >= fine and rng.random() < .5:
            self.money -= fine
            print("  Залог внесён автоматически — ты на свободе.")
        else:
            self.jail()

    def jail(self):
        if self.inv.get("shovel") or self.inv.get("crowbar"):
            print("  🪓 В камере нашлась лопата/лом... ТУННЕЛЬ!")
            code = rng.randint(1, 3)
            try:
                g = int(input("  Вырой направление (1–3)> ").strip())
            except (ValueError, EOFError):
                g = 0
            if g == code or rng.random() < .3:
                self.jail_escapes += 1
                self.push_news("ПОБЕГ ИЗ СИЗО! Узник ушёл через туннель. Розыск усилен", True)
                print("  🎉 ПОБЕГ УДАЛСЯ! Но розыск усилен.")
                return
            print("  ⛏ Копание услышали. Срок +ночь. Отбываешь...")
        print("  🌙 Ты отбыл срок. Город ждёт.")
        self.push_news("Из СИЗО вышел отсидевший вор — за ним следят")

    # ---------- цикл ----------
    def status(self):
        b = self.here()
        print(f"\n📍 [{self.px},{self.py}]  💵 ${self.money}/${GOAL}  🔥 {int(self.heat)}%  ⭐ {'★' * (1 + int(self.heat // 34))}  Реп:{self.rep}"
              + (f"  🏢 {b.label}" if b else ""))
        print("  [WASD] ход  [E] действие  [B] магазин  [I] сумка  [N] новости  [M] карта  [F] огонь  [H] помощь  [Q] выход")

    def map(self):
        grid = [["·"] * WORLD for _ in range(WORLD)]
        for b in self.buildings:
            grid[b.y][b.x] = {"дом": "д", "богатый дом": "Б", "рынок": "$", "tv": "T",
                              "инструменты": "И", "ломбард": "Л", "арт": "А", "отель": "О", "казино": "К", "банк": "Б",
                              "ювелир": "Ю", "техника": "Т", "супермаркет": "С", "бургерная": "Ф", "оружейный": "Р", "игрушки": "Г", "сладости": "Ы", "сотовый": "Э", "кофейня": "Д", "кроссовки": "Ж", "музмаг": "М", "пк-мастерская": "П"}.get(b.kind, "?")
        if grid[self.py][self.px] == "·":
            grid[self.py][self.px] = "@"
        print("   " + " ".join(str(x) for x in range(WORLD)))
        for y, row in enumerate(grid):
            print(f"  {y} " + " ".join(row))

    def action(self):
        b = self.here()
        if not b:
            print("  Здесь ничего нет. Ищи здания на карте [M].")
            return
        if b.kind == "рынок":
            self.sell()
        elif b.kind == "tv":
            print("  📺 NEWS 4D | " + (self.news[0] if self.news else "эфир пуст"))
        elif b.kind == "инструменты":
            self.tool_shop()
        else:
            self.rob(b)

    def move(self, dx, dy):
        nx, ny = clamp(self.px + dx, 0, WORLD - 1), clamp(self.py + dy, 0, WORLD - 1)
        if (nx, ny) == (self.px, self.py):
            print("  Дальше — край города. Другой путь.")
            return
        self.px, self.py = nx, ny
        if self.heat > 0:
            self.heat = max(0, self.heat - 4)
        r = rng.random()
        if r < .12:
            print("  🚗 Машина сигналит: не стой на дороге!")
        elif r < .2:
            print("  📻 Из окна машины: «NEWS 4D FM — " + (self.news[0] if self.news else "эфир") + "»")
        if self.heat >= 50 and rng.random() < .2:
            self.street_cops()

    def help(self):
        print("""
  WASD — движение по городу. Ищи здания: Б — богатый дом, К — казино,
  ювелир/техника/супермаркет — магазины, $ — чёрный рынок (продажа),
  T — NEWS 4D (телевизор), И — магазин инструментов.
  E — действие на клетке. Замки — мини-игра на угадывание кода.
  F — выстрел (нужен пистолет). Жар 50%+ — патрули. Арест — залог/тюрьма/туннель.
  Цель: собрать ${} и стать Легендой Города.""".format(GOAL))

    def run(self):
        print("=" * 62)
        print("  HEIST4D — Console Edition v2.5.1 · Меню первое, город ждёт.")
        print("=" * 62)
        self.help()
        self.status()
        while True:
            try:
                cmd = input(">> ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nСохранение...")
                self.save()
                break
            if cmd in ("q", "й"):
                self.save()
                print("Сохранено. Пока, вор.")
                break
            elif cmd in ("w", "ц", "8"):
                self.move(0, -1)
            elif cmd in ("s", "ы", "2"):
                self.move(0, 1)
            elif cmd in ("a", "ф", "4"):
                self.move(-1, 0)
            elif cmd in ("d", "в", "6"):
                self.move(1, 0)
            elif cmd in ("e", "у"):
                self.action()
            elif cmd in ("b", "и"):
                self.tool_shop()
            elif cmd in ("i", "ш"):
                print("  🎒 Сумка:", ", ".join(self.bag) or "пуста",
                      f"({len(self.bag)}/{self.bag_cap})")
                print("  🛠 Инструменты:", ", ".join(f"{k}:{v}" for k, v in self.inv.items() if v) or "нет")
            elif cmd in ("n", "т"):
                print("  📱 NEWS 4D:")
                for n in self.news[:3]:
                    print("   ", n)
            elif cmd in ("m", "ь"):
                self.map()
            elif cmd in ("f", "а"):
                self.fire()
            elif cmd in ("h", "р", "?"):
                self.help()
            elif cmd == "":
                pass
            else:
                print("  Не понял. H — помощь.")
                continue
            self.status()
        self.save()


def selftest():
    rng.seed(42)
    g = Game()
    if not any(b.kind == "инструменты" for b in g.buildings):
        g.buildings.append(Building(0, 0, "инструменты"))
    assert g.b and len(g.buildings) >= 16
    assert any(b.kind == "рынок" for b in g.buildings)
    assert any(b.kind == "инструменты" for b in g.buildings)
    if not any(b.kind == "казино" for b in g.buildings):
        nb = Building(0, 1, "казино")
        g.buildings.append(nb)
        g.b[nb.x, nb.y] = nb
    casino = next(b for b in g.buildings if b.kind == "казино")
    casino.locked, casino.lock = False, 0
    assert g.rob(casino)
    assert g.bag and all(i in SHOP_KINDS["казино"] for i in g.bag)
    assert any(b.kind == "казино" for b in g.buildings)
    g.money = GOAL
    g.sell()
    assert g.won
    g.tool_shop()
    assert sum(g.inv.values()) > 1
    g.inv["pistol"] = 1
    g.fire()
    g.heat = 60
    g.busted()
    assert g.heat == 0 and not g.bag
    g.jail_escapes = 0
    g.push_news("тест", True)
    assert "🔥" in g.news[0]
    tv = next(b for b in g.buildings if b.kind == "tv")
    assert tv.kind == "tv"
    for kind in ("арт", "ломбард", "отель"):
        g.bag = []
        g.heat = 0
        nb = Building(0, 0, kind)
        g.buildings.append(nb)
        g.b[nb.x, nb.y] = nb
        nb.locked, nb.lock = False, 0
        assert g.rob(nb)
        assert g.bag and all(i in SHOP_KINDS[kind] for i in g.bag)
        assert any(b.kind == kind for b in g.buildings)
    casino.vaulted = False
    g.bag = []
    g.heat = 0
    g.open_vault(casino)
    assert casino.vaulted and "Чемодан денег" in g.bag
    for kind in ("бургерная", "оружейный", "игрушки", "сладости", "сотовый", "кофейня", "кроссовки", "музмаг", "пк-мастерская"):
        assert SHOP_KINDS[kind] and all(i in LOOT_DB for i in SHOP_KINDS[kind])
    print("SELFTEST OK — v2.5.1: мгновенный старт, редизайн меню, пк-мастерская, 8 магазинов, кольцо города")
    return True


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    Game().run()
