# 📱 HEIST4D — Android APK

> ⚠️ **Текущий установщик — [releases/v2.5.1/heist4d.apk](../releases/v2.5.1/heist4d.apk)**
> (~1.5 МБ, versionCode 4 / versionName 2.5.1). **APK v2.6 ещё не собран**: в песочнице,
> где делалась v2.6, нет JDK и Android SDK (`java`, `keytool`, `aapt2`, `zipalign`,
> `apksigner` отсутствуют). Всё, что нужно для сборки, уже приготовлено — см.
> «Как собрать v2.6» ниже.
>
> 🔴 Важно: сам v2.5.1-APK **крэшится на генерации города** — в `LOOT_DB` не было
> предмета `Касса клуба`, который использовался в пуле лута (проверяется
> `node tools/smoke.mjs releases/v2.5.1/heist3d.html`). В v2.6 это исправлено, так что
> пересборка — ещё и первый рабочий установщик за две версии.

Игра внутри APK — тот же `heist3d.html`, только `importmap` переписан на локальные
модули (`releases/v2.6/apk-asset-index.html` уже подготовлен).

## Что внутри

- **Нативная обёртка WebView** (`com.heist4d.app`) — игра работает как 3D-приложение
- **Полностью офлайн**: Three.js r160 и все постэффекты (bloom) запакованы в assets — интернет не нужен
- **Горизонтальный режим** (sensorLandscape) + фуллскрин immersive — без статус-бара и кнопок
- Экран не гаснет во время игры, автоплей звука включён
- Управление как в браузерной версии: тач-джойстик слева, кнопки действий справа
- minSdk 24 (Android 7.0+), targetSdk 34

## Установка

1. Скачай `heist4d.apk` и скинь на телефон
2. Открой файл — Android спросит разрешение «устанавливать из неизвестных источников» → разреши для браузера/проводника
3. Установи и запускай. Иконка — золотой бриллиант над ночным городом — HEIST4D

> ⚠️ APK подписан самоподписанным (debug) ключом, поэтому Play Protect может показать предупреждение — нажми «Всё равно установить». Это нормально для игр не из Google Play.

## Сборка из исходников

APK собран вручную (без Gradle): `javac` → `d8` → `aapt2` → `zipalign` → `apksigner`.

Состав APK:

| Компонент | Описание |
|---|---|
| `assets/www/index.html` | игра (та же `heist3d.html`, importmap переписан на локальные модули) |
| `assets/three/build/three.module.js` | Three.js r160 (офлайн) |
| `assets/three/jsm/…` | EffectComposer, RenderPass, UnrealBloomPass, OutputPass и шейдеры |
| `classes.dex` | MainActivity — fullscreen WebView + перехват локальных модулей |

Нужно: JDK 17, Android SDK (platform-34, build-tools 34.0.0). Пересборка — те же шаги из этого описания, манифест и код активити минимальны.

## Как собрать v2.6

Нужны JDK 17+ и Android SDK (`build-tools/34.0.0`). Дальше — одна команда:

```bash
python3 tools/make_apk_asset.py releases/v2.6/heist3d.html releases/v2.6/apk-asset-index.html  # уже сделано
tools/build_apk.sh v2.6            # → releases/v2.6/heist4d.apk
```

`tools/build_apk.sh` берёт каркас v2.5.1 (`classes.dex`, `assets/three/**`, `res/**`,
`resources.arsc`), подменяет `assets/www/index.html` на v2.6, перекладывает ассет
без сжатия (`zip -0` — WebView-перехватчик читает STORED), делает `zipalign -p 4`
и `apksigner sign`. Проверка: `python3 tools/make_apk_asset.py --check releases/v2.6/apk-asset-index.html`.

Два замечания:

1. **Версия в манифесте** остаётся той, что в каркасе: `AndroidManifest.xml` внутри APK
   бинарный, `versionCode`/`versionName` правятся только через `aapt2` при полной
   пересборке проекта (javac → d8 → aapt2 → zipalign → apksigner). Игра внутри при этом
   уже v2.6 — бейдж в меню показывает `HEIST4D · v2.6 · ГОРОД ОТВЕЧАЕТ`.
2. **Подпись.** Если `~/.android/debug.keystore` отличается от того, которым подписан
   установленный на телефоне APK, Android попросит сначала удалить старую версию.
   Для обновления поверх передай тот же ключ: `KS=/path/to/keystore tools/build_apk.sh v2.6`.

## Что нового в игре для Android (v2.6)

Метро (клавиша **M** / кнопка 🚇 в HUD), игровые автоматы (**K** у казино), бомбы (**G** /
кнопка 🧨), блокпосты при 2★, финальный забег после джекпота, медтерминал в больнице,
3 слота сохранений + автосейв, 7 новых лавок и 453 предмета. Вибрация при взрывах и
прорыве блокпоста идёт через `navigator.vibrate` — в WebView она работает, если у
активности есть `android.permission.VIBRATE`; на устройствах без вибрации вызов просто
игнорируется (в коде есть guard). Тач-кнопки в HUD дополнились: 🧨 и 🚇.
