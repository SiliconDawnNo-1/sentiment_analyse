import asyncio, time

async def task(name, delay):
    print(f"{time.perf_counter():.2f} {name} 开始")
    await asyncio.sleep(delay)
    print(f"{time.perf_counter():.2f} {name} 结束")

async def main():
    await asyncio.gather(
        task("A", 1.0),
        task("B", 1.0),
        task("C", 1.0),
    )

asyncio.run(main())
