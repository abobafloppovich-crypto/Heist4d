#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HEIST4D — Python Edition (v2.6 «Город отвечает»)
Порт игры на pygame: ночной город, кражи, полиция, тюрьма,
чёрный рынок и система ИИ-новостей NEWS 4D (ТВ + телефон).

Запуск:
    pip install pygame
    python3 heist4d.py

Управление:
    WASD / стрелки — движение
    E — действие (взлом, кража, продажа, покупка)
    Q — телефон (лента новостей NEWS 4D)
    F — выстрел (нужен пистолет)
    M — метро (быстрое перемещение между станциями)
    K — игровой автомат (стоя рядом с казино)
    ESC — выход

Смерть/арест не конец: залог, отсидка или ПОБЕГ ТУННЕЛЬ!
"""
import json
import math
import os
import random
import sys

try:
    import pygame
except ImportError:
    print("Нужен pygame:  pip install pygame")
    sys.exit(1)

SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heist4d_save.json")
W, H = 960, 640
FPS = 60
GOAL = 15000
WORLD = 2200

CITY_BG = (18, 20, 28)
ROAD = (32, 35, 44)
ROAD_LINE = (216, 198, 106)
GRASS = (22, 36, 28)
HOUSE_P = [(143, 138, 128), (154, 143, 122), (127, 133, 120), (138, 127, 114)]
RICH = (217, 212, 200)
SHOP_C = (43, 51, 64)
UI_BG = (8, 12, 22)
UI_FG = (226, 232, 240)
GOLD = (245, 158, 11)
RED = (239, 68, 68)
GREEN = (74, 222, 128)
BLUE = (96, 165, 250)
PAWN_C = (185, 122, 87)
ART_C = (122, 90, 248)
HOTEL_C = (52, 211, 153)
CASINO_C = (146, 120, 40)
TOOLSHOP_C = (52, 78, 91)
BURGER_C = (217, 119, 6)
GUNSHOP_C = (220, 38, 38)
TOYS_C = (56, 189, 248)
SWEET_C = (244, 114, 182)
PHONES_C = (163, 230, 53)
COFFEE_C = (224, 164, 88)
SNEAK_C = (251, 113, 133)
MUSIC_C = (129, 140, 248)
PC_C = (94, 234, 212)
MINT_C = (253, 224, 71)
WATCH_C = (96, 165, 250)
FISH_C = (34, 211, 238)
GALLERY_C = (240, 171, 252)
MINE_C = (74, 222, 128)
HOSP_C = (134, 239, 172)
PIZZA_C = (251, 113, 133)
METRO_C = (30, 64, 175)
CAR_C = [(156, 163, 175), (30, 58, 95), (127, 29, 29), (30, 64, 50), (202, 138, 4)]

LOOT_DB = {
    "Кошелёк": 60, "Телефон": 220, "Ноутбук": 900, "Телевизор": 500,
    "Еда (партия)": 180, "Колёса (четвёрка)": 900, "Сумка-холодильник": 260,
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
    # v2.6 — монетный двор
    "Пачка новых купюр": 1500, "Гурт монет": 900, "Пробный слиток": 2600, "Штемпель монет": 1800,
    "Печатная форма": 1200, "Золотой дукат": 3200, "Сейф-кассета": 1600, "Мешок с медью": 700,
    # v2.6 — часовой бутик
    "Часы Patek": 4600, "Турбийон": 5800, "Часы с бриллиантами": 3900, "Коллекция циферблатов": 1900,
    "Карманные часы рококо": 1500, "Часовой механизм": 1100, "Витрина часов (съёмная)": 2400,
    # v2.6 — рыбный ряд
    "Икорка (банка)": 1700, "Белужина": 2200, "Осётрина (туша)": 1300, "Крабы (ящик)": 800,
    "Устрицы (лоток)": 900, "Роллы (сет)": 450, "Саке (бутыль)": 1200, "Коптильня (промышленная)": 1500,
    # v2.6 — арт-галерея
    "Полотно модернизма": 5400, "Инсталляция": 2600, "Надпись уличного автора": 7200, "Бронзовый торсо": 3300,
    "Ваза династии Мин": 4600, "Скетч гения": 1800, "Постер ретро (подпись)": 1000, "Пьедестал (бронза)": 1400,
    # v2.6 — майнинг-ферма
    "ASIC-майнер S19": 3600, "ASIC-майнер S21": 5200, "Ферма 6 GPU": 7600, "GPU-пул (стойка)": 6400,
    "Холодный кошелёк": 2900, "Флешка с приватниками": 4200, "Риг-каркас": 900, "Блок хешрейта (сувенир)": 1600,
    # v2.6 — больница
    "Дефибриллятор": 2000, "Монитор сердца": 1500, "Аппарат ИВЛ (портативный)": 3400, "УЗ-сканер": 2200,
    "Ящик вакцин": 1400, "Архив медкарт": 900, "Хирургический набор": 1800, "Инфузомат": 1700, "Каталка": 600,
    # v2.6 — пиццерия и разное
    "Печь для пиццы": 1300, "Пицца (термосумка)": 350, "Касса пиццерии": 1100, "Мука (мешок)": 200,
    "Сыр моцарелла (блок)": 400, "Кошелёк туриста": 300, "Портфель с акциями": 2700, "Антикварный компас": 1300,
    "Шахматные часы": 800, "Тубус с чертежами": 1500, "Палета косметики": 1600, "Драгмет (сейф-ящик)": 3100,
    "Касса клуба": 1400, "Топливо (канистры)": 500,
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
    "монетный двор": ["Пачка новых купюр", "Гурт монет", "Пробный слиток", "Штемпель монет", "Печатная форма", "Золотой дукат", "Сейф-кассета"],
    "часовой бутик": ["Часы Patek", "Турбийон", "Часы с бриллиантами", "Коллекция циферблатов", "Карманные часы рококо", "Часовой механизм"],
    "рыбный ряд": ["Икорка (банка)", "Белужина", "Осётрина (туша)", "Крабы (ящик)", "Устрицы (лоток)", "Роллы (сет)", "Саке (бутыль)"],
    "галерея": ["Полотно модернизма", "Инсталляция", "Надпись уличного автора", "Бронзовый торсо", "Ваза династии Мин", "Скетч гения"],
    "майнинг-ферма": ["ASIC-майнер S19", "ASIC-майнер S21", "Ферма 6 GPU", "GPU-пул (стойка)", "Холодный кошелёк", "Флешка с приватниками"],
    "больница": ["Дефибриллятор", "Монитор сердца", "Аппарат ИВЛ (портативный)", "УЗ-сканер", "Ящик вакцин", "Архив медкарт", "Хирургический набор"],
    "пиццерия": ["Печь для пиццы", "Пицца (термосумка)", "Касса пиццерии", "Мука (мешок)", "Сыр моцарелла (блок)"],
    "метро": [],
    "пк-мастерская": ["Видеокарта RTX 5090", "NVIDIA A100", "NVIDIA H100", "Ryzen Threadripper 7980X", "Core i9-14900KS", "AMD EPYC 9754", "Mac Studio M2 Ultra", "Видеокарта RTX 4090", "Оперативка DDR5 64GB", "Материнка TRX50", "Монитор 8K", "Серверная стойка"],
}
TOOLS = [
    {"id": "lockpick", "name": "Отмычка", "price": 150},
    {"id": "crowbar", "name": "Лом", "price": 300},
    {"id": "medkit", "name": "Аптечка", "price": 300},
    {"id": "shovel", "name": "Лопата (туннель)", "price": 250},
    {"id": "pistol", "name": "Пистолет", "price": 1200},
    {"id": "bomb", "name": "Бомба (взрывной ящик)", "price": 600},
    {"id": "keycard", "name": "Ключ-карта", "price": 900},
]

rng = random.Random()


def clamp(v, a, b):
    return max(a, min(b, v))


class Building:
    def __init__(self, x, y, w, h, kind, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.kind = kind
        self.color = color
        self.locked = kind not in ("рынок", "метро")
        self.lock = rng.randint(1, 3) if kind in ("банк", "ювелир", "казино", "арт", "оружейный", "монетный двор", "галерея", "майнинг-ферма", "часовой бутик") else (1 if rng.random() < .7 else 0)
        self.looted = False
        self.vaulted = False
        self.news = kind == "tv"


class Cop:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.speed = 2.6

    def update(self, px, py):
        d = math.hypot(px - self.x, py - self.y) or 1
        self.x += (px - self.x) / d * self.speed
        self.y += (py - self.y) / d * self.speed


class Car:
    def __init__(self, roads):
        self.axis = rng.choice(["h", "v"])
        self.road = rng.choice(roads)
        self.pos = rng.uniform(0, WORLD)
        self.speed = rng.uniform(120, 220) * rng.choice([-1, 1])
        self.color = rng.choice(CAR_C)
        self.rect = pygame.Rect(0, 0, 34, 20)
        self.update_rect()

    def update_rect(self):
        if self.axis == "h":
            self.rect = pygame.Rect(int(self.pos), int(self.road - 10), 34, 20)
        else:
            self.rect = pygame.Rect(int(self.road - 10), int(self.pos), 20, 34)

    def update(self):
        self.pos += self.speed / 60
        if self.pos > WORLD + 40:
            self.pos = -40
        if self.pos < -40:
            self.pos = WORLD + 40
        self.update_rect()


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("HEIST4D — Python Edition v2.6 «Город отвечает»")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 15, bold=True)
        self.small = pygame.font.SysFont("arial", 12)
        self.big = pygame.font.SysFont("arial", 30, bold=True)
        self.reset(full=True)

    def reset(self, full):
        self.money = 0
        self.heat = 0
        self.rep = 0
        self.bag = []
        self.bag_cap = 6
        self.inv = {"lockpick": 1, "crowbar": 0, "medkit": 0, "shovel": 0, "pistol": 0}
        self.won = False
        self.cars = [Car([300, 900, 1500]) for _ in range(14)]
        self.mode = "play"
        self.jail_escapes = 0
        self.jail_t = 0
        self.fine = 0
        self.mg = None
        self.tv = ""
        self.news = ["NEWS 4D в эфире: следим за Ночным Городом"]
        self.msg = "Найди дом, взломай дверь и выноси товары. Продавай на рынке (центр)."
        self.buildings = []
        self.cops = []
        self.cop_timer = 0
        self.news_timer = 12
        self.marquee = 0
        self.make_city()
        self.px, self.py = 60, 60

    def make_city(self):
        roads = [300, 900, 1500]
        palette = list(HOUSE_P)
        bx = 120
        while bx < WORLD - 200:
            bz = 100
            while bz < WORLD - 200:
                near_road_x = min(abs(bx - r) for r in roads) < 60
                near_road_z = min(abs(bz - r) for r in roads) < 60
                if not (near_road_x and near_road_z) and rng.random() < .8:
                    kind = rng.choice(["дом", "дом", "дом", "богатый дом", "супермаркет", "техника", "ювелир", "банк", "казино", "инструменты", "ломбард", "арт", "отель", "бургерная", "оружейный", "игрушки", "сладости", "сотовый", "кофейня", "кроссовки", "музмаг", "пк-мастерская", "монетный двор", "часовой бутик", "рыбный ряд", "галерея", "майнинг-ферма", "больница", "пиццерия"])
                    color = CASINO_C if kind == "казино" else TOOLSHOP_C if kind == "инструменты" else BURGER_C if kind == "бургерная" else GUNSHOP_C if kind == "оружейный" else TOYS_C if kind == "игрушки" else SWEET_C if kind == "сладости" else PAWN_C if kind == "ломбард" else ART_C if kind == "арт" else HOTEL_C if kind == "отель" else RICH if kind == "богатый дом" else PHONES_C if kind == "сотовый" else COFFEE_C if kind == "кофейня" else SNEAK_C if kind == "кроссовки" else MUSIC_C if kind == "музмаг" else PC_C if kind == "пк-мастерская" else MINT_C if kind == "монетный двор" else WATCH_C if kind == "часовой бутик" else FISH_C if kind == "рыбный ряд" else GALLERY_C if kind == "галерея" else MINE_C if kind == "майнинг-ферма" else HOSP_C if kind == "больница" else PIZZA_C if kind == "пиццерия" else SHOP_C if kind in SHOP_KINDS else palette[rng.randrange(len(palette))]
                    self.buildings.append(Building(bx, bz, rng.randint(130, 190), rng.randint(110, 160), kind, color))
                bz += rng.randint(260, 380)
            bx += rng.randint(280, 400)
        self.buildings.append(Building(WORLD // 2 - 90, WORLD // 2 - 60, 180, 120, "рынок", (74, 44, 44)))
        self.buildings.append(Building(WORLD // 2 + 160, WORLD // 2 - 60, 120, 90, "tv", (34, 38, 44)))
        self.buildings.append(Building(WORLD // 2 - 340, WORLD // 2 - 60, 120, 90, "инструменты", TOOLSHOP_C))
        # v2.6 — три станции метро: быстрый перемещение по городу
        for i, (mx, my) in enumerate(((360, 1180), (1240, 340), (1880, 1620))):
            self.buildings.append(Building(mx, my, 110, 80, "метро", METRO_C))
        self.cps = []          # блокпосты
        self.cp_timer = 6
        self.slot = None       # игровой автомат
        self.metro_rides = 0
        self.slot_spins = 0

    # ---------- новости ----------
    def push_news(self, text, hot=False):
        self.news.insert(0, ("🔥 " if hot else "📰 ") + text)
        del self.news[10:]
        self.tv = text
        self.msg = text

    def ambient_news(self):
        val = sum(LOOT_DB.get(i, 100) for i in self.bag)
        pool = []
        if self.money >= 10000:
            pool.append(f"В городе завёлся богатый вор: счёт уже ${self.money}. Полиция усилила патрули")
        if self.rep >= 30:
            pool.append(f"Криминальный авторитет набирает вес: репутация {self.rep}/100")
        if self.jail_escapes:
            pool.append("Туннельщик из СИЗО всё ещё на свободе — охрана усилена")
        if val >= 1500:
            pool.append(f"Ночная хроника: у вора с собой товаров на ${val}. Владельцы в панике")
        pool.append("Прогноз: ночью снова дождь. По крышам не гулять")
        pool.append("Чёрный рынок: спрос на электронику и люкс держится")
        pool.append("Дорожная хроника: инкассаторские рейсы под усиленной охраной")
        pool.append("Монетный двор усилил охрану: слухи о новой партии золотых дукатов")
        pool.append("Часовой бутик жалуется: «исчез турбийон, который ещё не привезли»")
        pool.append("Майнинг-ферма торгует хешрейтом дешевле — соседи жалуются на счёт за свет")
        pool.append("Больница «ЗЕЛЁНЫЙ КЛИН» ввела ночные наличные тарифы: очередей нет")
        if self.metro_rides:
            pool.append("Метро: пассажиры жалуются на аномальный поток подозрительных пассажиров")
        if self.slot_spins:
            pool.append(f"Казино: один игрок крутанул автоматов {self.slot_spins} раз — кассиры нервничают")
        if self.cps:
            pool.append("ГИБДД и патрули держат блокпосты на выездах из квартала")
        self.push_news(rng.choice(pool))

    # ---------- сохранение ----------
    def save(self):
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump({"money": self.money, "rep": self.rep, "inv": self.inv}, f)
        except OSError:
            pass

    def load(self):
        try:
            with open(SAVE_PATH, encoding="utf-8") as f:
                d = json.load(f)
            self.money = d.get("money", 0)
            self.rep = d.get("rep", 0)
            self.inv.update(d.get("inv", {}))
        except (OSError, ValueError):
            pass

    # ---------- события ----------
    def rob_building(self, b):
        if b.looted:
            if b.kind == "казино" and not b.vaulted:
                if not (self.inv["lockpick"] or self.inv["crowbar"]):
                    self.msg = "Хранилище казино! Нужна отмычка или лом."
                    return
                self.mg = {"b": b, "vault": True, "pos": 0, "dir": 1, "need": 4, "speed": 6, "done": 0}
                self.msg = "ХРАНИЛИЩЕ КАЗИНО: жми E в зелёной зоне!"
                return
            self.msg = "Здесь уже всё вынесли."
            return
        if b.locked and b.lock > 0:
            # v2.6: ключ-карта снимает замок без миниигры, бомба — вскрывает взломом
            if self.inv.get("keycard", 0) > 0:
                self.inv["keycard"] -= 1
                b.lock = 0
                self.heat = min(100, self.heat + 4)
                self.msg = "Ключ-карта сработала. Ты вошёл как сотрудник."
            elif self.inv.get("bomb", 0) > 0:
                self.inv["bomb"] -= 1
                b.lock = 0
                self.heat = min(100, self.heat + 26)
                self.push_news("Грохот в торговом ряду: взрывная дверь, свидетели в шоке", True)
                self.msg = "Бум! Дверь сорвало с петель. Розыск взлетел."
                if rng.random() < .6:
                    self.spawn_cops()
            else:
                self.mg = {"b": b, "pos": 0, "dir": 1, "need": b.lock, "speed": 4 + b.lock, "done": 0}
                self.msg = "Взлом: жми E в зелёной зоне!"
                return
        self.do_loot(b)

    def do_loot(self, b):
        b.looted = True
        pool = SHOP_KINDS.get(b.kind, list(LOOT_DB))
        n = 2 if b.kind == "дом" else 3 if b.kind == "богатый дом" else 4
        n = min(n, self.bag_cap - len(self.bag))
        for _ in range(n):
            item = rng.choice(pool)
            self.bag.append(item)
        big = b.kind in ("банк", "ювелир", "казино", "арт", "монетный двор", "галерея", "майнинг-ферма", "часовой бутик")
        self.heat = min(100, self.heat + (25 if big else 12))
        got = sum(LOOT_DB.get(i, 200) for i in self.bag)
        self.push_news(f"Кража в городе: {b.kind.upper()} обчистили! Пропало товаров на ${got}", big)
        if self.heat >= 50:
            self.spawn_cops()

    def open_vault(self, b):
        b.vaulted = True
        for it in ("Чемодан денег", "Банковские слитки", "Платиновый слиток"):
            if len(self.bag) < self.bag_cap + 3:
                self.bag.append(it)
        self.heat = min(100, self.heat + 30)
        got = sum(LOOT_DB.get(i, 200) for i in self.bag)
        self.push_news(f"\U0001F525 \u0414\u0416\u0415\u041a\u041f\u041e\u0422! \u0412\u0441\u043a\u0440\u044b\u0442\u043e \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0435 \u043a\u0430\u0437\u0438\u043d\u043e \u2014 \u0432 \u0441\u0443\u043c\u043a\u0435 \u0434\u043e\u0431\u044b\u0447\u0438 \u043d\u0430 ${got}!", True)
        if self.heat >= 50:
            self.spawn_cops()

    def sell(self):
        if not self.bag:
            self.msg = "Сумка пуста."
            return
        total = sum(LOOT_DB.get(i, 100) for i in self.bag)
        bonus = total * self.rep // 200
        self.money += total + bonus
        self.rep = min(100, self.rep + len(self.bag))
        self.push_news(f"Чёрный рынок: скуплена партия товара на ${total + bonus} (бонус репутации +${bonus})")
        self.bag = []
        if self.money >= GOAL and not self.won:
            self.won = True
            self.mode = "win"
            self.push_news(f"СЕНСАЦИЯ: в Ночном Городе появился легендарный вор — собрано ${GOAL}", True)
        self.save()

    def buy(self, t):
        if self.money < t["price"]:
            self.msg = "Не хватает денег!"
            return
        self.money -= t["price"]
        self.inv[t["id"]] = self.inv.get(t["id"], 0) + 1
        self.msg = f"Куплено: {t['name']}"
        if t["id"] == "medkit":
            self.heat = 0
        self.save()

    def spawn_cops(self):
        for _ in range(min(1 + self.heat // 40, 4)):
            self.cops.append(Cop(self.px + rng.uniform(-400, 400), self.py + rng.uniform(-400, 400)))

    def busted(self):
        self.fine = 300 * (1 + self.heat // 40)
        self.jail_t = 20 + 10 * (1 + self.heat // 40)
        self.bag = []
        self.cops = []
        self.heat = 0
        self.mode = "jail"
        self.push_news("Ночная облава: полиция задержала подозреваемого. Весь loot изъят", True)

    def escape_success(self):
        self.jail_escapes = getattr(self, "jail_escapes", 0) + 1
        self.mode = "play"
        self.push_news("ПОБЕГ ИЗ СИЗО! Узник ушёл через туннель. Розыск усилен", True)

    # ---------- цикл ----------
    def run(self):
        self.load()
        while True:
            dt = self.clock.tick(FPS) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    return
                if e.type == pygame.KEYDOWN:
                    self.on_key(e)
            if self.mode == "play":
                self.update_play(dt)
            elif self.mode == "mg":
                self.update_mg(dt)
            elif self.mode == "jail":
                self.jail_t -= dt
                if self.jail_t <= 0:
                    self.mode = "play"
                    self.msg = "Ты отбыл срок. Город ждёт."
            elif self.mode == "mgfail":
                self.mgfail_t -= dt
                if self.mgfail_t <= 0:
                    self.mode = "jail"
            self.marquee += dt * 60
            self.news_timer -= dt
            if self.news_timer <= 0:
                self.news_timer = rng.uniform(18, 30)
                self.ambient_news()
            self.draw()
            pygame.display.flip()

    def on_key(self, e):
        if e.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        if self.mode == "win":
            if e.key == pygame.K_e:
                self.mode = "play"
            return
        if self.mode == "play":
            if e.key == pygame.K_e:
                self.action()
            if e.key == pygame.K_f:
                self.fire()
            if e.key == pygame.K_k:
                self.open_slot()
            if e.key == pygame.K_m:
                self.metro_ride()
        elif self.mode == "slot":
            if e.key == pygame.K_e:
                self.slot = None
                self.mode = "play"
            elif e.key == pygame.K_k:
                self.slot_spin()
            elif e.key == pygame.K_1:
                self.slot["bet"] = 50
            elif e.key == pygame.K_2:
                self.slot["bet"] = 100
            elif e.key == pygame.K_3:
                self.slot["bet"] = 250
            if e.key == pygame.K_q:
                self.msg = "ТЕЛЕФОН | " + " // ".join(self.news[:3])
        elif self.mode == "jail":
            if e.key == pygame.K_1:
                self.msg = "Отбываешь срок..."
            if e.key == pygame.K_2:
                if self.money >= self.fine:
                    self.money -= self.fine
                    self.mode = "play"
                    self.push_news("Залог внесён — подозреваемый на свободе")
                else:
                    self.msg = "Не хватает на залог! Нажми 1 (сидеть) или 3 (копать)"
            if e.key == pygame.K_3:
                if not self.inv.get("shovel") and not self.inv.get("crowbar"):
                    self.msg = "Нужна лопата или лом, чтобы копать туннель!"
                    return
                self.mg = {"jail": True, "pos": 0, "dir": 1, "need": 3, "speed": 5, "done": 0}
                self.mode = "mg"

    def action(self):
        px, py = self.px, self.py
        for b in self.buildings:
            if math.hypot(b.rect.centerx - px, b.rect.centery - py) < 150:
                if b.kind == "рынок":
                    self.sell()
                elif b.kind == "инструменты":
                    self.tool_shop()
                elif b.kind == "tv":
                    self.msg = "NEWS 4D | " + (self.tv or "Эфир пуст")
                elif b.kind == "метро":
                    self.metro_ride(b)
                elif b.kind == "больница" and b.looted:
                    self.hospital_heal()
                else:
                    self.rob_building(b)
                return
        for t in TOOLS:
            if t["id"] == "lockpick":
                continue
        self.msg = "Рядом ничего нет. Подойди к зданию."

    SLOT_ICONS = ["Лимон", "Алмаз", "Подкова", "Ключ", "Клевер", "Звезда"]
    SLOT_PAY = {"Лимон": 6, "Алмаз": 14, "Подкова": 9, "Ключ": 5, "Клевер": 11, "Звезда": 8}

    def open_slot(self):
        near = [b for b in self.buildings if b.kind == "казино"
                and math.hypot(b.rect.centerx - self.px, b.rect.centery - self.py) < 190]
        if not near:
            self.msg = "Автоматы стоят только в казино. Нажми K у вывески «казино»."
            return
        if self.money < 50:
            self.msg = "Нужно минимум $50, чтобы крутить автомат."
            return
        self.slot = {"bet": 100, "reels": ["Лимон", "Лимон", "Лимон"],
                     "msg": "Ставка $100. Клавиши 1/2/3 — ставка, K — крутить, E — уйти."}
        self.mode = "slot"

    def slot_spin(self):
        if not self.slot:
            return
        bet = self.slot["bet"]
        if self.money < bet:
            self.slot["msg"] = "Не хватает на ставку — уменьши её (1/2/3)."
            return
        self.money -= bet
        self.slot_spins += 1
        reels = [rng.choice(self.SLOT_ICONS) for _ in range(3)]
        a, b, c = reels
        if a == b == c:
            win = int(bet * self.SLOT_PAY.get(a, 6))
        elif a == b or b == c or a == c:
            win = int(bet * 1.4)
        else:
            win = 0
        self.slot["reels"] = reels
        if win:
            self.money += win
            self.slot["msg"] = f"ВЫИГРЫШ ${win}" + (" — ДЖЕКПОТ!" if a == b == c else " (пара)")
            if a == b == c:
                self.rep = min(100, self.rep + 3)
                self.push_news(f"Автомат в казино выплатил джекпот ${win} — владелец нервничает", True)
                if rng.random() < .5:
                    self.heat = min(100, self.heat + 20)
                    self.spawn_cops()
        else:
            self.slot["msg"] = "Мимо. Фишки остались в автомате."
            if rng.random() < .15:
                self.heat = min(100, self.heat + 12)

    def metro_ride(self, b=None):
        stations = [x for x in self.buildings if x.kind == "метро"]
        if len(stations) < 2:
            self.msg = "Метро ещё не открыто."
            return
        if self.heat >= 60:
            self.msg = "Станции закрыты по розыску (две звезды и выше)."
            return
        if self.money < 60:
            self.msg = "Билет стоит $60 — не хватает наличных."
            return
        self.money -= 60
        others = [x for x in stations if x is not b] or stations
        dst = rng.choice(others)
        self.px, self.py = dst.rect.centerx, dst.rect.centery + dst.rect.height // 2 + 34
        self.metro_rides += 1
        self.push_news("Метро: камера узнала лицо, но вагон уже ушёл")
        self.msg = "Ты на другой станции метро."

    def hospital_heal(self):
        if self.money < 250:
            self.msg = "Процедура в медтерминале стоит $250."
            return
        if self.heat <= 0:
            self.msg = "Ты чист — отмывать нечего."
            return
        self.money -= 250
        self.heat = max(0, self.heat - 45)
        self.msg = "Медтерминал «ЗЕЛЁНЫЙ КЛИН»: справки подделаны, розыск спал."
        self.push_news("Ночной пациент оплатил процедуру наличными — регистратор молчит")

    def spawn_checkpoint(self):
        road = rng.choice([300, 900, 1500])
        axis = rng.choice(["h", "v"])
        pos = rng.uniform(240, WORLD - 240)
        self.cps.append({"x": pos if axis == "h" else road, "y": road if axis == "h" else pos})
        self.push_news("На дороге — ночной блокпост: патруль проверяет сумки", True)

    def hit_checkpoint(self, cp):
        self.cps.remove(cp)
        if self.money >= 300:
            self.money -= 300
            self.heat = max(0, self.heat - 25)
            self.msg = "Откупился за $300 — отпустили, розыск немного спал."
            self.push_news("На блокпосте оштрафовали подозрительного пешехода")
        else:
            self.msg = "На блокпосте наличных не нашлось — задержание!"
            self.busted()

    def tool_shop(self):
        for t in TOOLS:
            if self.inv.get(t["id"], 0) == 0:
                self.buy(t)
                return
        if self.inv.get("medkit", 0) < 3:
            self.buy(next(t for t in TOOLS if t["id"] == "medkit"))
            return
        self.msg = "Арсенал полный. Впереди — дело."

    def fire(self):
        if not self.inv.get("pistol"):
            self.msg = "Нет оружия. Купи пистолет в магазине инструментов."
            return
        shots = 0
        for c in self.cops[:]:
            if math.hypot(c.x - self.px, c.y - self.py) < 260:
                self.cops.remove(c)
                shots += 1
        if shots:
            self.heat = min(100, self.heat + 10)
            self.push_news("Стрельба в районе: патрули рассеяны, но розыск усилен", True)
        else:
            self.msg = "Выстрел в воздух. Копы в стороне."

    def update_mg(self, dt):
        m = self.mg
        m["pos"] += m["dir"] * m["speed"] * dt * 100
        if m["pos"] > 100:
            m["pos"] = 100
            m["dir"] = -1
        if m["pos"] < 0:
            m["pos"] = 0
            m["dir"] = 1
        keys = pygame.key.get_pressed()
        if keys[pygame.K_e]:
            zone_ok = 62 - m["pos"] <= 22
            if zone_ok:
                m["done"] += 1
                m["pos"] = 0
                m["speed"] += 1.2
                if m["done"] >= m["need"]:
                    self.mode = "play"
                    if m.get("jail"):
                        self.escape_success()
                    elif m.get("vault"):
                        self.open_vault(m["b"])
                    else:
                        m["b"].locked = False
                        self.do_loot(m["b"])
            else:
                self.mg = None
                if m.get("jail"):
                    self.jail_t += 15
                    self.msg = "Стражники услышали копание! +15 секунд"
                    self.mode = "jail"
                else:
                    self.heat = min(100, self.heat + 30)
                    self.push_news("Сработала сигнализация! Воры ушли, полиция ищет свидетелей", True)
                    if self.heat >= 50:
                        self.spawn_cops()
                    self.msg = "Замок сломан, сигнализация! Ты в розыске."
            pygame.event.clear(pygame.KEYDOWN)

    def update_city_timers(self, dt):
        self.cp_timer -= dt
        if self.cp_timer <= 0:
            self.cp_timer = rng.uniform(10, 18)
            if self.heat >= 60 and len(self.cps) < 2:
                self.spawn_checkpoint()
        for cp in list(self.cps):
            if math.hypot(cp["x"] - self.px, cp["y"] - self.py) < 46:
                self.hit_checkpoint(cp)
                break

    def update_play(self, dt):
        keys = pygame.key.get_pressed()
        sp = 240 * dt
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        npx = clamp(self.px + dx * sp, 20, WORLD - 20)
        npy = clamp(self.py + dy * sp, 20, WORLD - 20)
        for b in self.buildings:
            if b.rect.collidepoint(npx, npy):
                npx, npy = self.px, self.py
                break
        self.px, self.py = npx, npy
        if self.heat > 0:
            self.heat = max(0, self.heat - dt * 2)
        self.cop_timer -= dt
        if self.heat >= 50 and self.cop_timer <= 0:
            self.cop_timer = 6
            self.spawn_cops()
        for car in self.cars:
            car.update()
            if car.rect.collidepoint(int(self.px), int(self.py)):
                self.msg = "Машина сигналит: не стой на дороге!"
        for c in self.cops:
            c.update(self.px, self.py)
            if math.hypot(c.x - self.px, c.y - self.py) < 22:
                self.busted()
        self.update_city_timers(dt)

    # ---------- отрисовка ----------
    def draw(self):
        s = self.screen
        cam_x = clamp(self.px - W / 2, 0, WORLD - W)
        cam_y = clamp(self.py - H / 2, 0, WORLD - H)
        s.fill(CITY_BG)
        for r in (300, 900, 1500):
            pygame.draw.rect(s, ROAD, (0, r - cam_y - 45, W, 90))
            pygame.draw.rect(s, ROAD, (r - cam_x - 45, 0, 90, H))
            for i in range(0, W, 60):
                pygame.draw.rect(s, ROAD_LINE, (i + 20, r - cam_y - 2, 26, 4))
        for b in self.buildings:
            r = b.rect.move(-cam_x, -cam_y)
            if r.right < 0 or r.left > W or r.bottom < 0 or r.top > H:
                continue
            pygame.draw.rect(s, b.color, r, border_radius=4)
            pygame.draw.rect(s, (0, 0, 0), r, 2, border_radius=4)
            label = b.kind.upper()[:12]
            t = self.small.render(label, True, (20, 22, 28))
            s.blit(t, (r.centerx - t.get_width() // 2, r.centery - 6))
            if b.kind == "tv":
                pygame.draw.rect(s, (6, 16, 31), r.inflate(-18, -40))
                tv_color = GOLD if self.tv else (70, 80, 100)
                head = self.tv[:26] or "NEWS 4D..."
                t2 = self.small.render("NEWS 4D: " + head, True, tv_color)
                s.blit(t2, (r.left + 12, r.centery - 8))
                pygame.draw.circle(s, RED, (r.right - 18, r.top + 16), 4)
            if not b.looted and b.kind not in ("рынок", "tv", "инструменты"):
                pygame.draw.circle(s, GOLD if not b.locked else RED, (r.centerx, r.bottom - 8), 4)
        for car in self.cars:
            cr = car.rect.move(-cam_x, -cam_y)
            if -60 < cr.x < W + 60 and -60 < cr.y < H + 60:
                pygame.draw.rect(s, car.color, cr, border_radius=3)
                pygame.draw.rect(s, (0, 0, 0), cr, 1)
                pygame.draw.rect(s, (186, 230, 253), cr.inflate(-8, -10))
        pygame.draw.circle(s, (240, 200, 150), (int(self.px - cam_x), int(self.py - cam_y)), 9)
        pygame.draw.circle(s, (40, 30, 20), (int(self.px - cam_x), int(self.py - cam_y)), 9, 2)
        for c in self.cops:
            pygame.draw.circle(s, (59, 130, 246), (int(c.x - cam_x), int(c.y - cam_y)), 10)
            pygame.draw.circle(s, (255, 255, 255), (int(c.x - cam_x), int(c.y - cam_y)), 4)
        self.draw_hud()
        if self.mode == "jail":
            self.draw_jail()
        for cp in self.cps:
            r = pygame.Rect(int(cp["x"] - cam_x) - 26, int(cp["y"] - cam_y) - 14, 52, 28)
            pygame.draw.rect(s, (217, 119, 6), r, border_radius=3)
            pygame.draw.rect(s, (255, 236, 150), r.inflate(-12, -20))
            pygame.draw.circle(s, (59, 130, 246), (r.centerx + 30, r.centery), 7)
        if self.mode == "slot":
            self.draw_slot()
        if self.mode == "mg":
            self.draw_mg()
        if self.mode == "win":
            self.draw_win()

    def draw_hud(self):
        s = self.screen
        panel = pygame.Rect(8, 8, 460, 26)
        pygame.draw.rect(s, UI_BG, panel, border_radius=8)
        s.blit(self.font.render(f"${self.money} / ${GOAL}", True, GREEN), (18, 13))
        s.blit(self.font.render("Сумка: " + str(len(self.bag)) + "/" + str(self.bag_cap), True, UI_FG), (170, 13))
        stars = "★" * (1 + int(self.heat // 34)) + "☆" * (3 - 1 - int(self.heat // 34))
        s.blit(self.font.render(stars, True, RED if self.heat > 30 else UI_FG), (320, 13))
        s.blit(self.font.render("Реп: " + str(self.rep), True, GOLD), (390, 13))
        tools = " ".join(k + ":" + str(v) for k, v in self.inv.items() if v)
        t = self.small.render("Инструменты: " + (tools or "нет"), True, UI_FG)
        pygame.draw.rect(s, UI_BG, (8, 40, t.get_width() + 16, 22), border_radius=8)
        s.blit(t, (16, 44))
        msg = self.msg[:110]
        t = self.small.render(msg, True, UI_FG)
        pygame.draw.rect(s, UI_BG, (8, 68, min(W - 16, t.get_width() + 16), 22), border_radius=8)
        s.blit(t, (16, 72))
        ticker = "NEWS 4D: " + (self.tv or self.news[0])
        t = self.font.render(ticker, True, (219, 234, 254))
        bar = pygame.Rect(0, H - 34, W, 34)
        pygame.draw.rect(s, UI_BG, bar)
        pygame.draw.line(s, BLUE, (0, H - 34), (W, H - 34), 2)
        s.blit(self.font.render("NEWS 4D", True, GOLD), (10, H - 27))
        clip = s.get_clip()
        s.set_clip(pygame.Rect(110, H - 34, W - 120, 34))
        s.blit(t, (W - int(self.marquee * 2) % (t.get_width() + W), H - 27))
        s.set_clip(clip)
        s.blit(self.small.render("Q — телефон · E — действие · F — огонь", True, (100, 116, 139)), (W - 280, H - 50))

    def draw_slot(self):
        s = self.screen
        box = pygame.Rect(W // 2 - 220, H // 2 - 130, 440, 260)
        pygame.draw.rect(s, UI_BG, box, border_radius=14)
        pygame.draw.rect(s, GOLD, box, 3, border_radius=14)
        head = self.big.render("ИГРАЛЬНЫЙ АВТОМАТ", True, GOLD)
        s.blit(head, (box.centerx - head.get_width() // 2, box.top + 16))
        if self.slot:
            for i, icon in enumerate(self.slot["reels"]):
                r = pygame.Rect(box.left + 30 + i * 132, box.top + 64, 118, 96)
                pygame.draw.rect(s, (18, 28, 48), r, border_radius=10)
                pygame.draw.rect(s, (60, 76, 110), r, 2, border_radius=10)
                t = self.small.render(icon[:6], True, UI_FG)
                s.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
            m = self.small.render(self.slot["msg"], True, UI_FG)
            s.blit(m, (box.centerx - m.get_width() // 2, box.top + 176))
            b = self.small.render(f"ставка ${self.slot['bet']} · наличные ${int(self.money)} · 1/2/3 — ставка · K — крутить · E — уйти", True, (148, 163, 184))
            s.blit(b, (box.centerx - b.get_width() // 2, box.bottom - 26))

    def draw_jail(self):
        s = self.screen
        box = pygame.Rect(W // 2 - 240, H // 2 - 120, 480, 240)
        pygame.draw.rect(s, UI_BG, box, border_radius=14)
        pygame.draw.rect(s, RED, box, 2, border_radius=14)
        s.blit(self.big.render("ТЮРЬМА", True, RED), (box.centerx - 60, box.y + 16))
        s.blit(self.font.render(f"Срок: {max(0, int(self.jail_t))} сек   Залог: ${self.fine}", True, UI_FG),
               (box.centerx - 150, box.y + 66))
        s.blit(self.font.render("[1] Отсидеть   [2] Залог   [3] КОПАТЬ ТУННЕЛЬ (лопата/лом)", True, GOLD),
               (box.centerx - 210, box.y + 110))
        s.blit(self.small.render("NEWS 4D: " + (self.tv or "город обсуждает твой арест"), True, (148, 163, 184)),
               (box.centerx - 190, box.y + 160))

    def draw_mg(self):
        s = self.screen
        m = self.mg
        title = "ПОБЕГ — ТУННЕЛЬ" if m.get("jail") else "ВЗЛОМ ЗАМКА"
        box = pygame.Rect(W // 2 - 200, H // 2 - 90, 400, 180)
        pygame.draw.rect(s, UI_BG, box, border_radius=14)
        pygame.draw.rect(s, GREEN, box, 2, border_radius=14)
        s.blit(self.big.render(title, True, UI_FG), (box.centerx - 130, box.y + 12))
        cx, cy, rad = box.centerx, box.centery + 20, 80
        pygame.draw.circle(s, (30, 41, 59), (cx, cy), rad, 14)
        zone_start = math.radians(-90 - 39.6)
        zone_end = math.radians(-90 + (22 / 100) * 360 - 39.6)
        pygame.draw.arc(s, GREEN, pygame.Rect(cx - rad, cy - rad, rad * 2, rad * 2), math.degrees(zone_start), math.degrees(zone_end), 14)
        ang = math.radians(-90 + (m["pos"] / 100) * 360)
        pygame.draw.line(s, (255, 255, 255), (cx, cy),
                         (cx + math.cos(ang) * (rad - 10), cy + math.sin(ang) * (rad - 10)), 5)
        s.blit(self.font.render(f"Пины: {m['done']}/{m['need']} — жми E в зелёной зоне", True, UI_FG),
               (box.centerx - 160, box.bottom - 30))


    def draw_win(self):
        s = self.screen
        box = pygame.Rect(W // 2 - 240, H // 2 - 110, 480, 220)
        pygame.draw.rect(s, UI_BG, box, border_radius=14)
        pygame.draw.rect(s, GOLD, box, 2, border_radius=14)
        s.blit(self.big.render("🏆 ЛЕГЕНДА ГОРОДА", True, GOLD), (box.centerx - 170, box.y + 20))
        s.blit(self.font.render(f"Собрано: ${self.money}. Репутация: {self.rep}/100. Город у твоих ног.", True, UI_FG),
               (box.centerx - 220, box.y + 76))
        s.blit(self.small.render(f"автостеалсов вынесено: {len([b for b in self.buildings if b.looted])} · метро: {self.metro_rides} · спинов: {self.slot_spins} · станций: {len(self.cps)}", True, (148, 163, 184)),
               (box.centerx - 220, box.y + 104))
        s.blit(self.font.render("[E] продолжить налёты   [ESC] выход", True, GREEN),
               (box.centerx - 160, box.y + 130))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        g = Game()
        g.load()
        for _ in range(120):
            g.update_play(1 / 60)
            g.ambient_news()
        g.busted()
        assert g.mode == "jail"
        g.inv["shovel"] = 1
        g.mg = {"jail": True, "pos": 0, "dir": 1, "need": 3, "speed": 5, "done": 0}
        g.mode = "mg"
        g.escape_success()
        assert g.mode == "play" and g.jail_escapes == 1
        g.bag = ["Ноутбук", "Видеокарта"]
        g.sell()
        assert g.money > 0
        g.mode = "play"
        g.won = False
        g.money = GOAL
        g.bag = ["Джекпот-кубок"]
        g.sell()
        assert g.mode == "win" and g.won
        g.mode = "play"
        cb = Building(100, 100, 130, 120, "казино", CASINO_C)
        g.do_loot(cb)
        assert g.bag and all(i in SHOP_KINDS["казино"] for i in g.bag)
        assert len(g.cars) >= 10
        # v2.6 — новые лавки, метро, автоматы, блокпосты
        assert len([b for b in g.buildings if b.kind == "метро"]) == 3
        for kind in ("монетный двор", "часовой бутик", "рыбный ряд", "галерея", "майнинг-ферма", "больница", "пиццерия"):
            assert kind in SHOP_KINDS and all(i in LOOT_DB for i in SHOP_KINDS[kind]), kind
        assert all(v in LOOT_DB for row in SHOP_KINDS.values() for v in row)
        assert len(LOOT_DB) >= 200
        new_v26 = [k for k in SHOP_KINDS if k in ("монетный двор", "часовой бутик", "рыбный ряд", "галерея", "майнинг-ферма", "больница", "пиццерия")]
        assert len(new_v26) == 7
        assert sum(len(SHOP_KINDS[k]) for k in new_v26) >= 40
        for b in g.buildings:
            if b.kind == "метро":
                g.heat = 0
                g.money = 1000
                before = (g.px, g.py)
                g.metro_ride(b)
                assert (g.px, g.py) != before and g.metro_rides == 1 and g.money == 940
                break
        g.heat = 70
        g.cps = []
        g.spawn_checkpoint()
        assert len(g.cps) == 1
        cp = g.cps[0]
        g.money = 500
        g.hit_checkpoint(cp)
        assert g.cps == [] and g.money == 200
        g.spawn_checkpoint()
        g.draw()
        g.cps = []
        cb = Building(100, 100, 130, 120, "казино", CASINO_C)
        g.buildings.append(cb)
        g.px, g.py = cb.rect.centerx, cb.rect.centery
        g.money = 1000
        g.mode = "play"
        g.open_slot()
        assert g.mode == "slot", g.msg
        assert g.slot and g.slot["bet"] == 100
        g.slot_spin()
        g.draw()          # экран автомата + блокпосты должны отрисовываться
        for _ in range(8):
            g.slot_spin()
        assert g.slot_spins >= 8 and g.money > 0
        g.slot = None
        g.mode = "play"
        g.buildings.remove(cb)
        g.heat = 60
        g.money = 1000
        g.hospital_heal()
        assert g.heat < 60 and g.money == 750
        g.cars[0].update()
        g.cars[0].update_rect()
        assert g.cars[0].rect.w in (20, 34)
        g.inv["crowbar"] = 0
        g.tool_shop()
        assert g.inv["crowbar"] == 1
        g.inv["pistol"] = 1
        g.fire()
        assert any(b.kind == "инструменты" for b in g.buildings)
        for kind in ("арт", "ломбард", "отель"):
            g.bag = []
            g.heat = 0
            nb = Building(100, 100, 130, 120, kind, (99, 99, 99))
            g.buildings.append(nb)
            g.do_loot(nb)
            assert g.bag and all(i in SHOP_KINDS[kind] for i in g.bag)
        assert any(b.kind == "арт" for b in g.buildings)
        cb2 = Building(200, 200, 130, 120, "казино", CASINO_C)
        cb2.looted = True
        g.bag = []
        g.heat = 0
        g.open_vault(cb2)
        assert cb2.vaulted and "Чемодан денег" in g.bag
        assert "хранилищ" in g.news[0].lower()
        for kind in ("бургерная", "оружейный", "игрушки", "сладости", "сотовый", "кофейня", "кроссовки", "музмаг", "пк-мастерская"):
            assert SHOP_KINDS[kind] and all(i in LOOT_DB for i in SHOP_KINDS[kind])
        print("SELFTEST OK — v2.6 «Город отвечает»: 7 новых лавок, метро, игровые автоматы, блокпосты, медтерминал, ключ-карта и бомба, 200+ предметов")
        pygame.quit()
        sys.exit(0)
    Game().run()
