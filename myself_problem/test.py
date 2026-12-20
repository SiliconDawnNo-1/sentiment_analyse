import asyncio

async def foo():
    print("foo 开始")
    await asyncio.sleep(5)
    print("foo 结束")
    return 42

async def main():
    print("main before")
    t = asyncio.create_task(foo())
    print("main after create_task")
    print("main got")

asyncio.run(main())
