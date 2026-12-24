#!/usr/bin/env bash
# HEIST4D — сборка Android APK из готового HTML-ассета.
#
#   tools/build_apk.sh [версия] [базовый-apk]
#   tools/build_apk.sh v2.6                     # → releases/v2.6/heist4d.apk
#   tools/build_apk.sh v2.6 releases/v2.5.1/heist4d.apk
#
# Что делает: берёт готовый APK-каркас (classes.dex + assets/three/* + res/*),
# подменяет в нём assets/www/index.html на свежую игру, пересобирает архив
# (ассеты — STORED, как требует WebView-перехватчик), zipalign + apksigner.
#
# НУЖНО: JDK 17+ (keytool) и Android SDK (zipalign, apksigner).
# В песочнице сборки v2.6 их НЕ БЫЛО — поэтому APK v2.6 не выпущен.
#
# ВАЖНО про подпись: если ключ отличается от того, которым подписан
# установленный на телефоне APK, Android попросит сначала удалить старую
# версию. Чтобы обновляться поверх, укажи тот же keystore: KS=/path/to/debug.keystore
set -euo pipefail

VER="${1:-v2.6}"
BASE="${2:-releases/v2.5.1/heist4d.apk}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ASSET="$ROOT/releases/$VER/apk-asset-index.html"
OUT="$ROOT/releases/$VER/heist4d.apk"
KS="${KS:-$HOME/.android/debug.keystore}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

say() { printf '\033[36m==\033[0m %s\n' "$*"; }
die() { printf '\033[31mОШИБКА:\033[0m %s\n' "$*" >&2; exit 1; }

# --- проверки окружения ---
for b in unzip zip; do command -v "$b" >/dev/null || die "не найдена утилита $b"; done
BIN="$(dirname "$(command -v zipalign 2>/dev/null || true)")"
if [ ! -e "$BASE" ]; then die "нет базового APK: $BASE"; fi
if [ ! -e "$ASSET" ]; then
  die "нет готового ассета $ASSET — создай его:
    python3 tools/make_apk_asset.py $ROOT/releases/$VER/heist3d.html $ASSET"
fi
command -v zipalign  >/dev/null || die "zipalign не найден → поставь Android SDK (build-tools 34.0.0) и добавь в PATH: \$ANDROID_HOME/build-tools/34.0.0"
command -v apksigner >/dev/null || die "apksigner не найден → тот же build-tools"
command -v keytool   >/dev/null || die "keytool не найден → нужен JDK 17+"

say "игра:      $ASSET ($(wc -c < "$ASSET") байт)"
say "каркас:    $BASE"

# --- версия внутри файла версий (справочно) ---
VNAME="${VER#v}"
CODE="${CODE:-$(( 4 + ${VNAME%%.*} * 0 + 1 ))}"
say "versionName=$VNAME · versionCode=$CODE (в манифесте остаётся как в каркасе — манифест бинарный, правится только через aapt2/пересборку проекта)"

# --- распадаем каркас, меняем один ассет ---
mkdir -p "$WORK/www"
cd "$WORK"
unzip -q "$ROOT/$BASE" -d "$WORK"
[ -f "assets/www/index.html" ] || die "в каркасе нет assets/www/index.html"
cp "$ASSET" assets/www/index.html
say "ассет подменён: $(grep -c 'appassets.local' assets/www/index.html) ссылки на локальный three"

# --- собираем, подписываем, ровняем ---
cp "$ROOT/$BASE" "$WORK/out.unsigned.apk"
zip -q -0 "$WORK/out.unsigned.apk" assets/www/index.html      # -0 = STORED, как в оригинале
zipalign -p -f 4 "$WORK/out.unsigned.apk" "$WORK/out.aligned.apk"

if [ ! -e "$KS" ]; then
  say "нет keystore — создаю самоподписанный debug-ключ: $KS"
  mkdir -p "$(dirname "$KS")"
  keytool -genkeypair -v -keystore "$KS" -alias androiddebugkey \
    -storepass android -keypass android -keyalg RSA -keysize 2048 \
    -validity 10000 -dname "CN=HEIST4D Debug, OU=Game, O=Heist4d, L=KC, S=MO, C=US" >/dev/null
fi
apksigner sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
  --out "$OUT" "$WORK/out.aligned.apk"
apksigner verify --print-certs "$OUT" >/dev/null

say "готово: $OUT ($(du -h "$OUT" | cut -f1))"
say "проверка содержимого:"
unzip -l "$OUT" | grep -E "index.html|three.module.js|classes.dex" || true
echo
echo "Не забудь поднять версию в AndroidManifest.xml при полной пересборке проекта"
echo "(javac → d8 → aapt2 → zipalign → apksigner), иначе установщик продолжит показывать"
echo "versionName каркаса. Игра внутри уже v$VNAME — об этом говорит бейдж в меню."
