from pathlib import Path

AUDIO_DIR = Path("assets/audio")
EXPECTED = ["radio_174.mp3", "radio_232.mp3", "radio_648.mp3", "radio_832.mp3"]

actual_files = {p.name: p for p in AUDIO_DIR.iterdir()} if AUDIO_DIR.exists() else {}
print("Файлы в assets/audio:", list(actual_files.keys()))

for name in EXPECTED:
    p = actual_files.get(name)
    if not p:
        print(f"[ОШИБКА 404] Точное имя '{name}' отсутствует (проверьте регистр/пробелы)!")
        continue

    size = p.stat().st_size
    head = p.read_bytes()[:16]

    if b"git-lfs.github.com" in p.read_bytes()[:128]:
        print(f"[ОШИБКА LFS] '{name}' — это указатель Git LFS ({size} байт), не аудио!")
    elif size < 10_000:
        print(f"[ОШИБКА РАЗМЕРА] '{name}' слишком мал ({size} байт).")
    elif head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"\xff\xfa"):
        print(f"[OK] '{name}' — валидный MP3 ({size / 1024:.1f} КБ).")
    elif head.startswith(b"OggS"):
        print(f"[НЕ MP3] '{name}' внутри является OGG Vorbis/Opus — нужна перекодировка!")
    elif head.startswith(b"RIFF"):
        print(f"[НЕ MP3] '{name}' внутри является WAV — нужна перекодировка!")
    elif b"ftyp" in head:
        print(f"[НЕ MP3] '{name}' внутри является M4A/MP4 — нужна перекодировка!")
    elif head.lstrip().startswith((b"<!DOC", b"<html", b"<HTML")):
        print(f"[НЕ MP3] '{name}' содержит HTML-страницу вместо аудио!")
    else:
        print(f"[ПОДОЗРИТЕЛЬНО] '{name}' имеет нестандартный заголовок {head[:8]!r} — перекодируйте.")