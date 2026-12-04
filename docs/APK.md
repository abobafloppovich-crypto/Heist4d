# 📱 HEIST4D — Android APK

Готовый APK лежит в [releases/v2.5.1/heist4d.apk](../releases/v2.5.1/heist4d.apk) (~1.5 МБ, версия 2.5.1 / versionCode 4).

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
