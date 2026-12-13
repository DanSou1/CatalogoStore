import asyncio,os
from playwright.async_api import async_playwright
D=os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':520})
        for v in ['hook','i1','i2','i3','i4','i5','i6','i7']:
            await pg.goto(f'file://{D}/overlay.html?v={v}'); await pg.wait_for_timeout(500)
            await pg.locator('#c').screenshot(path=f'{D}/{v}.png',omit_background=True)
        await b.close()
asyncio.run(main())
