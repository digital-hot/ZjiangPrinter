import asyncio
import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from bleak import BleakClient

# Налаштування
printer_address = "9A1C4924-1162-4EB5-9909-4531947776DF"
CHARACTERISTIC_UUID = "49535343-8841-43f4-a8d4-ecbe34729bb3"

SOURCE_FOLDER = "/Volumes/Data/druk"
ARCHIVE_FOLDER = "/Volumes/Data/druk/arhiv"

# Функція заміни українських символів для CP866
def to_cp866_safe(text):
    mapping = str.maketrans({
        'і': 'i', 'І': 'I',
        'ї': 'i', 'Ї': 'I',
        'є': 'e', 'Є': 'E',
        'ґ': 'g', 'Ґ': 'G',
    })
    return text.translate(mapping)

async def print_file(file_path):
    async with BleakClient(printer_address) as client:
        print(f"Підключено до принтера для {os.path.basename(file_path)}")

        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in lines:
            safe_line = to_cp866_safe(line)
            await client.write_gatt_char(CHARACTERISTIC_UUID, safe_line.encode("cp866") + b'\n')

        # Відрізання чека
        #await client.write_gatt_char(CHARACTERISTIC_UUID, b'\x1D\x56\x00')
        print(f"Файл {os.path.basename(file_path)} надіслано на принтер!")

    # Перемістити в архів
    os.makedirs(ARCHIVE_FOLDER, exist_ok=True)
    shutil.move(file_path, os.path.join(ARCHIVE_FOLDER, os.path.basename(file_path)))
    print(f"Файл {os.path.basename(file_path)} переміщено в архів")

# Обробник подій файлової системи
class PrintHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".txt"):
            print(f"Знайдено новий файл: {event.src_path}")
            asyncio.run(print_file(event.src_path))

if __name__ == "__main__":
    print(f"Старт моніторингу папки: {SOURCE_FOLDER}")
    event_handler = PrintHandler()
    observer = Observer()
    observer.schedule(event_handler, SOURCE_FOLDER, recursive=False)
    observer.start()

    try:
        while True:
            pass  # тримаємо процес живим
    except KeyboardInterrupt:
        observer.stop()
    observer.join()