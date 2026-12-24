#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HEIST4D — подготовка HTML-игры к укладке внутрь APK.

Заменяет CDN-ссылки Three.js в importmap на локальный перехватываемый адрес
`https://appassets.local/...`, который MainActivity отдаёт из assets/ — так игра
работает полностью офлайн.

    python3 tools/make_apk_asset.py heist3d.html releases/v2.6/apk-asset-index.html
    python3 tools/make_apk_asset.py --check releases/v2.6/apk-asset-index.html

Никаких зависимостей. После этого — tools/build_apk.sh v2.6
"""
import re
import sys

CDN_MAP = [
    (re.compile(r"https://unpkg\.com/three@[\d.]+/build/three\.module\.js"),
     "https://appassets.local/three/build/three.module.js"),
    (re.compile(r"https://unpkg\.com/three@[\d.]+/examples/jsm/"),
     "https://appassets.local/three/examples/jsm/"),
]
LOCAL = "appassets.local"


def convert(text: str) -> tuple[str, int]:
    n = 0
    for pat, repl in CDN_MAP:
        text, k = pat.subn(repl, text)
        n += k
    return text, n


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--check":
        src = open(argv[2], encoding="utf-8").read()
        bad = src.count("unpkg.com")
        print(f"{argv[2]}: локальных ссылок {src.count(LOCAL)}, CDN-ссылок {bad}")
        if bad or src.count(LOCAL) < 2:
            print("ОШИБКА: importmap не переведён на локальные модули")
            return 1
        print("OK: ассет готов к укладке в APK")
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    src_path, dst_path = argv[1], argv[2]
    text = open(src_path, encoding="utf-8").read()
    out, n = convert(text)
    if "unpkg.com" in out:
        print("ОШИБКА: остались ссылки на unpkg — проверь importmap", file=sys.stderr)
        return 1
    open(dst_path, "w", encoding="utf-8").write(out)
    print(f"{src_path} → {dst_path}: заменено ссылок {n}, размер {len(out.encode())} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
