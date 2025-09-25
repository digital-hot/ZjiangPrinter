import asyncio
from bleak import BleakClient

printer_address = "9A1C4924-1162-4EB5-9909-4531947776DF"

async def print_services():
    async with BleakClient(printer_address) as client:
        print("Підключено до принтера")
        for service in client.services:
            print(f"Service: {service.uuid}")
            for char in service.characteristics:
                print(f"  Characteristic: {char.uuid} - Properties: {char.properties}")

asyncio.run(print_services())