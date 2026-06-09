import os
import asyncio
import json
import base64
import traceback
import random

import websockets
from playwright.async_api import async_playwright


async def handle_event(page, ev):
    action = ev.get('action')
    try:
        if action == 'click':
            x = ev.get('x')
            y = ev.get('y')
            await page.mouse.click(x, y)
        elif action == 'keypress':
            key = ev.get('key')
            await page.keyboard.press(key)
        elif action == 'scroll':
            dx = ev.get('dx', 0)
            dy = ev.get('dy', 0)
            await page.mouse.wheel(dx, dy)
        elif action == 'navigate':
            url = ev.get('url')
            if url:
                await page.goto(url)

        # Only add delay for discrete actions (clicks/typing).
        # High-frequency events like scrolling need to be processed immediately.
        if action != 'scroll':
            await asyncio.sleep(random.uniform(0.05, 0.18))
    except Exception:
        print('Error handling event', traceback.format_exc())


def stealth_scripts():
    # scripts to run in page context before any other scripts
    scripts = []
    # hide webdriver
    scripts.append("Object.defineProperty(navigator, 'webdriver', {get: () => false})")
    # languages
    scripts.append("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
    # plugins - mock common plugins
    scripts.append("Object.defineProperty(navigator, 'plugins', {get: () => { const p = [1,2,3]; p.item=()=>null; p.namedItem=()=>null; return p; }})")
    # chrome runtime
    scripts.append("window.chrome = { runtime: {}, loadTimes: function() {}, csi: function() {}, app: {} }")
    return scripts


def more_stealth_scripts():
    s = []
    # overwrite hardwareConcurrency and deviceMemory
    s.append("Object.defineProperty(navigator, 'hardwareConcurrency', {get: () => 8})")
    s.append("Object.defineProperty(navigator, 'deviceMemory', {get: () => 8})")
    # permissions query hack
    s.append("const originalQuery = window.navigator.permissions.query; window.navigator.permissions.query = (params) => params.name === 'notifications' ? Promise.resolve({state: 'denied'}) : originalQuery(params);")
    # emulate webgl vendor/renderer
    s.append("const getParameter = WebGLRenderingContext.prototype.getParameter; WebGLRenderingContext.prototype.getParameter = function(parameter) { if (parameter === 37445) return 'Intel Inc.'; if (parameter === 37446) return 'Intel Iris OpenGL Engine'; return getParameter.apply(this, arguments); };")
    # Platform and Vendor
    s.append("Object.defineProperty(navigator, 'platform', {get: () => 'Win32'})")
    s.append("Object.defineProperty(navigator, 'vendor', {get: () => 'Google Inc.'})")
    return s


async def run():
    ws_url = os.environ.get('BACKEND_WS_URL')
    if not ws_url:
        print('BACKEND_WS_URL not set')
        return

    async with async_playwright() as p:
        # Use a common Chrome user agent
        ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'

        browser = await p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-blink-features=AutomationControlled'])
        context = await browser.new_context(user_agent=ua, locale='en-US', viewport={'width':1280,'height':800}, timezone_id='UTC')

        # inject stealth scripts
        for s in stealth_scripts():
            await context.add_init_script(s)
        for s in more_stealth_scripts():
            await context.add_init_script(s)

        page = await context.new_page()
        await page.goto('https://www.google.com')

        async with websockets.connect(ws_url, max_size=None) as ws:
            async def send_frames():
                try:
                    while True:
                        # perform minor random mouse movement occasionally to simulate activity
                        if random.random() < 0.15:
                            try:
                                vw = page.viewport_size or {'width':1280,'height':800}
                                mx = random.randint(50, vw['width'] - 50)
                                my = random.randint(50, vw['height'] - 50)
                                # Move mouse smoothly over several steps to appear human
                                await page.mouse.move(mx, my, steps=random.randint(10, 25))
                            except Exception:
                                pass

                        b = await page.screenshot(full_page=False)
                        b64 = base64.b64encode(b).decode()
                        payload = json.dumps({'type': 'frame', 'data': 'data:image/png;base64,' + b64})
                        await ws.send(payload)
                        await asyncio.sleep(0.5)
                except Exception:
                    print('send_frames ended', traceback.format_exc())

            async def recv_events():
                try:
                    async for msg in ws:
                        try:
                            data = json.loads(msg)
                        except Exception:
                            continue
                        if data.get('type') == 'event':
                            ev = data.get('event', {})
                            await handle_event(page, ev)
                except Exception:
                    print('recv_events ended', traceback.format_exc())

            await asyncio.gather(send_frames(), recv_events())


if __name__ == '__main__':
    asyncio.run(run())
