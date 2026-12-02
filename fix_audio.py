import shutil
import subprocess
from pathlib import Path

AUDIO_DIR = Path("assets/audio")
TARGETS = ["radio_232.mp3", "radio_832.mp3"]
ALL_FILES = ["radio_174.mp3", "radio_232.mp3", "radio_648.mp3", "radio_832.mp3"]


def get_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise RuntimeError(
            "Не найден ffmpeg. Выполните в терминале:\n"
            "  pip install imageio-ffmpeg"
        )


def is_valid_mp3(path: Path) -> bool:
    head = path.read_bytes()[:16]
    return head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"\xff\xfa")


def main() -> None:
    ffmpeg = get_ffmpeg()
    print(f"Используется ffmpeg: {ffmpeg}\n")

    for name in TARGETS:
        src = AUDIO_DIR / name
        if not src.is_file():
            print(f"[ПРОПУСК] Не найден файл: {src}")
            continue

        tmp = AUDIO_DIR / f"{src.stem}_fixed.mp3"
        cmd = [
            ffmpeg, "-y",
            "-i", str(src),
            "-vn",
            "-map_metadata", "-1",
            "-ar", "44100",
            "-ac", "2",
            "-b:a", "128k",
            "-c:a", "libmp3lame",
            str(tmp),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not tmp.is_file() or tmp.stat().st_size < 10_000:
            print(f"[ОШИБКА] Не удалось перекодировать {name}:\n{res.stderr}")
            if tmp.exists():
                tmp.unlink()
            continue

        backup = AUDIO_DIR / f"{src.stem}.orig.bak"
        src.replace(backup)
        tmp.replace(src)
        backup.unlink()
        print(f"[ГОТОВО] {name} перекодирован в MP3 ({src.stat().st_size / 1024:.1f} КБ)")

    print("\n--- Итоговая проверка ---")
    for name in ALL_FILES:
        p = AUDIO_DIR / name
        if p.is_file() and is_valid_mp3(p):
            print(f"[OK] {name} — валидный MP3 ({p.stat().st_size / 1024:.1f} КБ)")
        else:
            print(f"[ОШИБКА] {name} — не является валидным MP3!")


if __name__ == "__main__":
    main()