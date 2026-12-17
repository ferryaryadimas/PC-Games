#!/usr/bin/env python3
"""Suite uji Point Coffee v1.4.7 — alur lama + pelanggan 2D + regresi Fase0/Fase1 (BARU27-38)."""
import asyncio, os, re, threading, functools, http.server, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8143
results = []

def check(name, cond, extra=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  << {extra}'))

async def px_nonblank(page):
    return await page.evaluate("""() => {
        const c = document.getElementById('customer-canvas');
        if (!c) return -1;
        const g = c.getContext('2d');
        const d = g.getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 10) n++;
        return n;
    }""")

async def canvas_url(page):
    return await page.evaluate("() => document.getElementById('customer-canvas').toDataURL('image/png')")

async def serve_current_order(page, _retry=1):
    """ Racik & sajikan pesanan yang tampil di kartu order. """
    # segarkan kesabaran pelanggan supaya tidak kabur di tengah proses mekanis
    await page.evaluate('() => window.PC_TEST_REFRESH && window.PC_TEST_REFRESH()')
    badge = await page.inner_text('#order-temp-badge')
    temp = 'iced' if 'ICED' in badge.upper() else 'hot'
    await page.click('#btn-cup-' + temp)

    hint = await page.inner_text('#order-hint')
    hint_core = hint.split('Racik:')[-1]
    m = re.search(r'(\d+)\s*[×x]\s*Espresso', hint_core)
    shots = int(m.group(1)) if m else 1

    name2id = {
        'Air Panas': 'water', 'Es Batu': 'ice', 'Susu Segar': 'milk',
        'Gula Aren': 'palm_sugar', 'Karamel': 'caramel', 'Cokelat': 'chocolate',
        'Coffee Jelly': 'jelly', 'Susu Manis': 'condensed_milk',
        'Pistachio': 'pistachio', 'Lychee': 'lychee',
        'Matcha': 'matcha', 'Teh': 'teh', 'Lemon': 'lemon', 'Peach': 'peach',
        'Jahe': 'jahe', 'Kiwi': 'kiwi', 'Alpukat': 'alpukat', 'Oreo': 'oreo',
        'Berry': 'berry', 'Pandan': 'pandan', 'Almond': 'almond',
    }

    for _ in range(shots):
        await page.click('#btn-brew')
        for _ in range(60):
            if (await page.inner_text('#espresso-count-badge')).strip().startswith('1/'):
                break
            await page.wait_for_timeout(60)
        await page.click('#btn-pour')

    parts = hint_core.split(' + ')
    for part in parts:
        part = part.strip()
        if not part or 'Espresso' in part:
            continue
        ing = name2id.get(part)
        if ing:
            await page.click(f'#ing-btn-{ing}')

    # proses mesin pendukung (tah/b blender/shaker/steam susu)
    try:
        proc_badge = await page.inner_text('#order-process-badge')
    except Exception:
        proc_badge = ''
    pb_low = proc_badge.lower()
    for short, key in [('blender', 'blend'), ('shaker', 'shake'), ('susu', 'froth'), ('teh', 'tea')]:
        if short in pb_low:
            await page.click(f'#machine-{key}')
            await page.wait_for_selector(f'#machine-{key}.is-done', timeout=6000)

    # refresh sabar sekali lagi tepat sebelum klik: akselerasi rAF ×10 bisa menghabiskan
    # patience selama langkah-langkah mekanis (pelanggan kabur → Rp0)
    await page.evaluate('() => window.PC_TEST_REFRESH && window.PC_TEST_REFRESH()')
    await page.click('#btn-serve')
    await page.wait_for_timeout(450)
    rev = (await page.inner_text('#hud-revenue')).strip()
    if rev in ('Rp0', 'Rp0 ') and _retry > 0:
        # gagal (kabur/validasi) → sajikan pelanggan berikutnya sebagai percobaan ulang
        return await serve_current_order(page, _retry - 1)

async def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    js_errors = []
    with open(os.path.join(ROOT, 'index.html'), encoding='utf-8') as f:
        html_source = f.read()
    async with async_playwright() as p:
        # CHROME_PATH (opsional): pakai binary Chromium lokal, mis. lingkungan CI
        # tanpa akses ke CDN Playwright. Tanpa env ini → browser bawaan Playwright.
        chrome = os.environ.get('CHROME_PATH')
        browser = await p.chromium.launch(
            executable_path=chrome, args=['--no-sandbox'] if chrome else [])
        ctx = await browser.new_context(viewport={'width': 390, 'height': 844})
        # percepat waktu shift ×10 (rAF) supaya shift 90 dtk ≈ 9 dtk nyata
        await ctx.add_init_script("""
            (() => {
                const orig = window.requestAnimationFrame.bind(window);
                const t0 = performance.now();
                window.requestAnimationFrame = cb => orig(ts => cb(t0 + (ts - t0) * 10));
                try { Object.defineProperty(navigator, 'vibrate', { configurable: true, value: undefined }); } catch (e) {}
            })();
        """)
        page = await ctx.new_page()
        page.on('pageerror', lambda e: js_errors.append('PAGEERROR: ' + str(e)))
        page.on('console', lambda m: js_errors.append('CONSOLE: ' + m.text)
                if m.type == 'error' and 'favicon' not in m.text else None)

        await page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')

        # ---------- LAMA: layar judul, hero, mode lokal ----------
        await page.wait_for_selector('#screen-title', state='visible', timeout=15000)
        check('LAMA01 layar judul tampil', True)
        logo_ok = await page.evaluate(
            "() => { const i = document.getElementById('title-logo'); return !!i && i.complete && i.naturalWidth > 0; }")
        check('LAMA02 logo resmi termuat', logo_ok)
        await page.wait_for_function(
            "document.getElementById('title-cloud-label').textContent.includes('Lokal')", timeout=8000)
        check('LAMA03 mode lokal aktif (tanpa Firebase)', True)

        logo_bytes = os.path.getsize(os.path.join(ROOT, 'assets', 'logo-point-coffee.png'))
        check('BARU32 logo terkompresi di bawah 100KB', logo_bytes < 100_000, f'{logo_bytes} bytes')
        pause_markup = re.search(r'<div id="modal-pause"[\s\S]*?</h2>', html_source)
        pause_icon_count = len(re.findall(r'data-icon="pause"', pause_markup.group(0))) if pause_markup else 0
        check('BARU33 markup modal pause hanya punya satu ikon', pause_icon_count == 1, f'jumlah={pause_icon_count}')
        target_curve = re.search(
            r'function getDailyTarget\(day = profile\.day\)\s*\{\s*return Math\.min\(75000 \+ \(day - 1\) \* 20000, 450000\);\s*\}',
            html_source)
        check('BARU34 kurva target harian memiliki batas Rp450.000', bool(target_curve))

        # Regression check di host non-lokal: hook harus tertutup; ?pcdebug opt-in tetap jalan.
        fake_host_page = await ctx.new_page()
        async def fake_host_route(route):
            if route.request.is_navigation_request():
                await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=html_source)
            else:
                await route.abort()
        await fake_host_page.route('http://pc-games.test/**', fake_host_route)
        await fake_host_page.goto('http://pc-games.test/', wait_until='domcontentloaded')
        await fake_host_page.wait_for_selector('#screen-title', state='visible', timeout=15000)
        await fake_host_page.wait_for_function(
            "document.getElementById('title-cloud-label').textContent.includes('Lokal')", timeout=8000)
        hook_types = await fake_host_page.evaluate("""() => Object.fromEntries(
            ['PC_TEST_REFRESH', 'PC_TEST_FINISH', 'PC_DEBUG', 'PC_SESSION_KEY']
                .map(name => [name, typeof window[name]])
        )""")
        check('BARU35 hook test/debug tidak terekspos di host publik',
              all(kind == 'undefined' for kind in hook_types.values()), str(hook_types))

        await fake_host_page.goto('http://pc-games.test/?pcdebug', wait_until='domcontentloaded')
        await fake_host_page.wait_for_function("typeof window.PC_TEST_FINISH === 'function'", timeout=10000)
        debug_hook_type = await fake_host_page.evaluate("typeof window.PC_TEST_FINISH")
        check('BARU36 opt-in ?pcdebug mengaktifkan hook lokal', debug_hook_type == 'function', debug_hook_type)

        # Host HTTP non-lokal tidak punya WebCrypto: jangan simpan hash fallback local:...
        await fake_host_page.goto('http://pc-games.test/', wait_until='domcontentloaded')
        await fake_host_page.wait_for_selector('#screen-title', state='visible', timeout=15000)
        crypto_state = await fake_host_page.evaluate(
            "() => ({ secure: isSecureContext, subtle: typeof crypto.subtle })")
        await fake_host_page.click('#title-auth-actions button:has-text("Daftar Baru")')
        await fake_host_page.wait_for_selector('#form-register', state='visible')
        fake_email = f"guard{int(__import__('time').time() * 1000)}@mail.test"
        await fake_host_page.fill('#reg-name', 'Barista Aman')
        await fake_host_page.fill('#reg-email', fake_email)
        await fake_host_page.fill('#reg-password', 'dilarang123')
        await fake_host_page.fill('#reg-password-confirm', 'dilarang123')
        await fake_host_page.click('#btn-submit-register')
        await fake_host_page.wait_for_function("""() => {
            const box = document.getElementById('auth-error-box');
            return box && !box.classList.contains('hidden') && /https|koneksi aman/i.test(box.textContent);
        }""", timeout=10000)
        password_guard = await fake_host_page.evaluate("""() => ({
            message: document.getElementById('auth-error-box').textContent,
            stillOnRegister: !document.getElementById('form-register').classList.contains('hidden'),
            lobbyShown: !document.getElementById('screen-lobby').classList.contains('hidden'),
            passwordStored: Object.keys(localStorage).some(k => k.startsWith('pc_pass_'))
                || Object.values(localStorage).some(v => String(v).includes('dilarang123'))
        })""")
        check('BARU37 register ditolak tanpa WebCrypto dan tidak menyimpan sandi',
              not crypto_state['secure'] and crypto_state['subtle'] == 'undefined'
              and 'https' in password_guard['message'].lower()
              and password_guard['stillOnRegister'] and not password_guard['lobbyShown']
              and not password_guard['passwordStored'],
              f'crypto={crypto_state} state={password_guard}')
        await fake_host_page.close()

        mani = await page.eval_on_selector_all('link[rel="manifest"]', 'els => els.length')
        icon = await page.eval_on_selector_all('link[rel="apple-touch-icon"]', 'els => els.length')
        check('LAMA16 PWA terpasang (manifest + ikon)', mani == 1 and icon == 1, f'mani={mani} icon={icon}')

        # ---------- BARU: tombol periksa update di Pengaturan ----------
        await page.click('button[title^="Pengaturan"]:visible')
        await page.wait_for_selector('#modal-settings', state='visible')
        await page.click('#btn-check-update')
        await page.wait_for_function(
            "() => (document.getElementById('toast-msg') || {}).textContent.includes('versi terbaru')",
            timeout=10000)
        upd = (await page.inner_text('#toast-msg')).strip()
        check('BARU20 tombol update memberi kabar', 'versi terbaru' in upd, upd)
        await page.click('#modal-settings button:has-text("✕")')
        await page.wait_for_selector('#modal-settings', state='hidden')

        # ---------- LAMA: register → lobby ----------
        await page.click('#title-auth-actions button:has-text("Daftar Baru")')
        await page.wait_for_selector('#form-register', state='visible')
        ts = str(int(__import__('time').time()))
        email = f'bro.test{ts}@mail.com'
        await page.fill('#reg-name', 'Bro Andi')
        await page.fill('#reg-email', email)
        await page.fill('#reg-password', 'rahasia123')
        await page.fill('#reg-password-confirm', 'rahasia123')
        await page.click('#btn-submit-register')
        await page.wait_for_selector('#screen-lobby', state='visible', timeout=15000)
        day1 = (await page.inner_text('#lobby-day')).strip()
        check('LAMA04 register → lobby (Hari 1)', day1 == '1', day1)

        # ---------- LAMA: foto katalog ----------
        await page.wait_for_selector('#lobby-menu-preview img')
        nw = await page.eval_on_selector('#lobby-menu-preview img', 'img => img.naturalWidth')
        check('LAMA05 foto katalog termuat (320px)', nw == 320, f'naturalWidth={nw}')

        # ---------- LAMA: detail minuman unggulan ----------
        await page.evaluate("""() => {
            const el = document.getElementById('lobby-featured-name');
            const btn = el.closest('[onclick]') || el;
            btn.click();
        }""")
        await page.wait_for_selector('#modal-drink-detail', state='visible')
        dname = (await page.inner_text('#detail-drink-name')).strip()
        check('LAMA06 detail minuman unggulan terbuka', len(dname) > 2, dname)
        await page.evaluate("""() => {
            const modal = document.getElementById('modal-drink-detail');
            const btns = [...modal.querySelectorAll('button')];
            const b = btns.find(x => /^(✕|×|tutup.*|tutup)$/i.test(x.textContent.trim())) || btns[btns.length - 1];
            b.click();
        }""")
        await page.wait_for_selector('#modal-drink-detail', state='hidden')

        # ---------- MULAI SHIFT ----------
        await page.click('button:has-text("BUKA COUNTER")')
        await page.wait_for_selector('#screen-game', state='visible')
        # amankan durasi shift selama seluruh test mekanis (anti modal ringkasan mendadak)
        await page.evaluate('() => window.PC_TEST_REFRESH && window.PC_TEST_REFRESH()')
        await page.wait_for_timeout(700)

        # ---------- BARU: animasi pelanggan 2D ----------
        has_canvas = await page.query_selector('#customer-canvas') is not None
        check('BARU01 canvas pelanggan ada', has_canvas)

        npx = await px_nonblank(page)
        check('BARU02 avatar tergambar (px>400)', npx > 400, f'px={npx}')

        u1 = await canvas_url(page)
        await page.wait_for_timeout(350)
        u2 = await canvas_url(page)
        check('BARU03 animasi hidup (frame berubah)', u1 != u2)

        bgpx = await page.evaluate("""() => {
            const c = document.getElementById('cafe-bg-canvas');
            if (!c || c.width < 10) return -1;
            const g = c.getContext('2d');
            const d = g.getImageData(0, 0, Math.min(c.width, 240), Math.min(c.height, 240)).data;
            let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 10) n++;
            return n;
        }""")
        check('BARU17 latar kafe studio tergambar', bgpx > 500, f'px={bgpx}')

        # katalog menu baru (6 halaman pointcoffee.id)
        n_menu = await page.evaluate('() => window.PC_MENU_COUNT || 0')
        check('BARU18 katalog menu ≥ 50 item', n_menu >= 50, f'n={n_menu}')

        n_chips = await page.eval_on_selector_all('#machine-rack .machine-chip', 'els => els.length')
        check('BARU19 rak mesin = 4 alat', n_chips == 4, f'n={n_chips}')

        dlg_vis = await page.evaluate(
            "() => { const d = document.getElementById('order-dialogue'); return !!d && !d.classList.contains('hidden'); }")
        check('BARU04 balon dialog pesanan tampil', dlg_vis)

        order_name = (await page.inner_text('#order-name')).strip()
        dlg_text = (await page.inner_text('#dialogue-text')).strip()
        check('BARU05 dialog = nama pesanan', order_name in dlg_text, f'[{order_name}] vs [{dlg_text}]')

        nwords = await page.eval_on_selector_all('#dialogue-text .sub-word', 'els => els.length')
        check('BARU06 kata karaoke ≥ 3', nwords >= 3, f'words={nwords}')

        await page.wait_for_timeout(1600)
        nspoken = await page.eval_on_selector_all('#dialogue-text .sub-word-spoken', 'els => els.length')
        check('BARU07 karaoke maju (kata terucap)', nspoken > 0, f'spoken={nspoken}')

        # dialog tetap ada setelah selesai (tidak bikin layout lompat)
        dlg_vis2 = await page.evaluate(
            "() => !document.getElementById('order-dialogue').classList.contains('hidden')")
        check('BARU08 dialog tetap setelah selesai', dlg_vis2)

        lay = await page.evaluate("""() => {
            const card = document.getElementById('order-card');
            const game = document.getElementById('screen-game');
            const cr = card.getBoundingClientRect(), gr = game.getBoundingClientRect();
            const a = document.getElementById('customer-avatar').getBoundingClientRect();
            const c = document.getElementById('customer-canvas').getBoundingClientRect();
            return {
                ov: card.scrollHeight - card.clientHeight,
                bottomOk: cr.bottom <= gr.bottom + 1,
                hScroll: document.documentElement.scrollWidth - window.innerWidth,
                avatarOk: c.left >= a.left - 1 && c.right <= a.right + 1 && c.bottom <= a.bottom + 1
                    && c.width > 40 && c.height > 60
            };
        }""")
        check('BARU09 kartu pesanan tidak meluber', lay['ov'] <= 8, str(lay))
        check('BARU10 tidak ada scroll horizontal', lay['hScroll'] <= 1, str(lay))
        check('BARU11 avatar muat rapi di wadah', lay['avatarOk'], str(lay))
        check('BARU12 bubble dalam layar game', lay['bottomOk'], str(lay))

        w1 = float(re.search(r'([\d.]+)', await page.get_attribute('#patience-bar', 'style') or '100').group(1))
        await page.wait_for_timeout(700)
        w2 = float(re.search(r'([\d.]+)', await page.get_attribute('#patience-bar', 'style') or '100').group(1))
        check('BARU13 bar kesabaran berjalan', w2 < w1, f'{w1} -> {w2}')

        mood = (await page.inner_text('#customer-mood')).strip()
        check('BARU14 label mood tampil', len(mood) > 2, mood)

        # ---------- FASE0 BARU27: difficulty & petunjuk dibekukan saat shift ----------
        await page.evaluate("() => window.setDifficulty('pro')")
        await page.evaluate("() => window.toggleSettingHints()")
        dbg = await page.evaluate('() => window.PC_DEBUG()')
        check('BARU27a difficulty dibekukan saat shift',
              dbg.get('difficulty') == 'normal', str(dbg.get('difficulty')))
        check('BARU27b petunjuk dibekukan saat shift',
              dbg.get('hintsOn') is True, str(dbg.get('hintsOn')))
        # kembalikan setting seperti semula agar tes berikutnya konsisten
        await page.evaluate("() => { window.setDifficulty('normal'); window.toggleSettingHints(); }")

        # ---------- LAMA: sajikan pesanan → pendapatan ----------
        await serve_current_order(page)
        await page.wait_for_timeout(400)
        rev = (await page.inner_text('#hud-revenue')).strip()
        check('LAMA07 sajikan pesanan → pendapatan naik', rev not in ('Rp0', 'Rp0 '), rev)

        dlg_after = (await page.inner_text('#dialogue-text')).strip()
        check('BARU15 pelanggan baru bicara setelah disajikan', dlg_after != dlg_text and len(dlg_after) > 3,
              f'{dlg_text!r} -> {dlg_after!r}')
        npx2 = await px_nonblank(page)
        check('BARU16 avatar pelanggan baru tergambar', npx2 > 400, f'px={npx2}')

        # ---------- FASE0 BARU28: konfirmasi sebelum buang omzet shift ----------
        await page.evaluate('() => { window.pauseShift(); window.quitShiftToLobby(); }')
        await page.wait_for_selector('#modal-quit-confirm', state='visible', timeout=3000)
        qamt = (await page.inner_text('#quit-confirm-amount')).strip()
        check('BARU28a konfirmasi keluar shift menampilkan omzet',
              qamt.startswith('Rp') and qamt != 'Rp0', qamt)
        await page.click('#btn-quit-cancel')
        await page.wait_for_selector('#modal-pause', state='visible', timeout=3000)
        check('BARU28b batal → kembali ke pause, shift masih jalan', True)
        await page.evaluate('() => window.resumeShift()')

        # ---------- FASE0 BARU29: flush save saat tab ditutup (pagehide) ----------
        flushed = await page.evaluate("""async () => {
            window.toggleSettingSfx();                      // jadwalkan save (debounce 400ms)
            window.dispatchEvent(new Event('pagehide'));   // paksa flush sinkron
            const keys = Object.keys(localStorage).filter(k => k.startsWith('pc_udata_'));
            for (const k of keys) {
                try {
                    const d = JSON.parse(localStorage.getItem(k));
                    if (d && d.settings && d.settings.sfx === false) return true;
                } catch (e) {}
            }
            return false;
        }""")
        check('BARU29 pagehide flush tersimpan tanpa menunggu debounce', flushed)
        # kembalikan SFX seperti semula
        await page.evaluate("() => { window.toggleSettingSfx(); window.dispatchEvent(new Event('pagehide')); }")

        # ---------- FASE0 BARU30: snapshot shift + tawaran lanjutkan setelah reload ----------
        rev_before = (await page.inner_text('#hud-revenue')).strip()
        snap_ok = await page.evaluate("() => !!localStorage.getItem('pc_shift_snapshot')")
        check('BARU30a snapshot shift tersimpan di localStorage', snap_ok)
        await page.reload(wait_until='domcontentloaded')
        await page.wait_for_selector('#title-logged-actions', state='visible', timeout=15000)
        await page.click('button:has-text("LANJUTKAN BERMAIN")')
        await page.wait_for_selector('#screen-lobby', state='visible')
        await page.wait_for_selector('#modal-resume-shift', state='visible', timeout=5000)
        check('BARU30b tawaran "Lanjutkan Shift" muncul setelah reload', True)
        await page.click('#btn-resume-continue')
        await page.wait_for_selector('#screen-game', state='visible', timeout=8000)
        rev_after = (await page.inner_text('#hud-revenue')).strip()
        check('BARU30c omzet dipulihkan saat resume',
              rev_after == rev_before and rev_after != 'Rp0', f'{rev_before} -> {rev_after}')

        # ---------- LAMA: shift selesai → ringkasan ----------
        await page.evaluate('() => window.PC_TEST_FINISH && window.PC_TEST_FINISH()')
        await page.wait_for_selector('#modal-summary', state='visible', timeout=40000)
        sday = (await page.inner_text('#sum-day')).strip()
        check('LAMA08 shift selesai → ringkasan Hari 1', sday == '1', sday)
        await page.click('#modal-summary button:has-text("Ke Lobby")')
        await page.wait_for_selector('#screen-lobby', state='visible')
        day2 = (await page.inner_text('#lobby-day')).strip()
        check('LAMA09 kembali ke lobby → Hari 2', day2 == '2', day2)

        # ---------- LAMA: reload → progres tersimpan ----------
        await page.reload(wait_until='domcontentloaded')
        await page.wait_for_selector('#title-logged-actions', state='visible', timeout=15000)
        await page.click('button:has-text("LANJUTKAN BERMAIN")')
        await page.wait_for_selector('#screen-lobby', state='visible')
        day2b = (await page.inner_text('#lobby-day')).strip()
        check('LAMA10 reload → Hari 2 tersimpan', day2b == '2', day2b)

        # ---------- LAMA: SFX mati → reload masih mati ----------
        await page.click('button[title^="Pengaturan"]:visible')
        await page.wait_for_selector('#modal-settings', state='visible')
        haptic_state = await page.evaluate("""() => ({
            disabled: document.getElementById('toggle-haptic').disabled,
            on: document.getElementById('toggle-haptic').classList.contains('on'),
            note: document.getElementById('haptic-support-note').textContent,
            api: typeof navigator.vibrate
        })""")
        check('BARU38 haptic tanpa API dimatikan + menampilkan catatan',
              haptic_state['api'] == 'undefined' and haptic_state['disabled'] and not haptic_state['on']
              and 'tidak didukung' in haptic_state['note'].lower(), str(haptic_state))
        cls_on = await page.get_attribute('#toggle-sfx', 'class')
        check('LAMA11a switch SFX awal ON', 'on' in (cls_on or '').split(), cls_on)
        await page.click('#toggle-sfx')
        cls_off = await page.get_attribute('#toggle-sfx', 'class')
        check('LAMA11b SFX bisa dimatikan', 'off' in (cls_off or '').split(), cls_off)
        await page.wait_for_timeout(800)  # debounce simpan
        await page.reload(wait_until='domcontentloaded')
        await page.wait_for_selector('#title-logged-actions', state='visible', timeout=15000)
        await page.click('button[title^="Pengaturan"]:visible')
        await page.wait_for_selector('#modal-settings', state='visible')
        cls_after = await page.get_attribute('#toggle-sfx', 'class')
        check('LAMA11 SFX-mati bertahan setelah reload', 'off' in (cls_after or '').split(), cls_after)

        # ---------- LAMA: logout → tamu Hari 1 ----------
        await page.click('#settings-logged-box button:has-text("Keluar")')
        await page.wait_for_selector('#title-auth-actions', state='visible', timeout=10000)
        await page.click('button:has-text("Mode Tamu")')
        await page.wait_for_selector('#screen-lobby', state='visible', timeout=10000)
        guest_day = (await page.inner_text('#lobby-day')).strip()
        check('LAMA12 logout → tamu Hari 1', guest_day == '1', guest_day)

        # ---------- LAMA: password salah ditolak → login benar pulihkan ----------
        await page.click('button[title^="Pengaturan"]:visible')
        await page.wait_for_selector('#modal-settings', state='visible')
        await page.click('#settings-logged-box button:has-text("Keluar")')
        await page.wait_for_selector('#title-auth-actions', state='visible', timeout=10000)
        await page.click('button:has-text("MASUK (LOGIN)")')
        await page.wait_for_selector('#form-login', state='visible')
        await page.fill('#login-email', email)
        await page.fill('#login-password', 'salah-sandi')
        await page.click('#btn-submit-login')
        await page.wait_for_selector('#auth-error-box:not(.hidden)', timeout=8000)
        check('LAMA13 password salah ditolak', True)
        await page.fill('#login-password', 'rahasia123')
        await page.click('#btn-submit-login')
        await page.wait_for_selector('#screen-lobby', state='visible', timeout=15000)
        day_restored = (await page.inner_text('#lobby-day')).strip()
        check('LAMA14 login ulang → Hari 2 pulih', day_restored == '2', day_restored)

        # ---------- BARU22-26: progresi unlock menu + lencana (achievement) ----------
        ach = await page.evaluate('() => window.PC_ACH ? window.PC_ACH() : { unlocked: -1, ids: [] }')
        check('BARU22 lencana Cangkir Pertama terbuka', 'first_cup' in ach['ids'], f"ids={ach['ids']}")
        far_locked = all(x not in ach['ids'] for x in ('money_1jt', 'day_7', 'cups_100', 'cups_10'))
        check('BARU23 lencana jauh belum terbuka (progression)', far_locked, f"n={ach['unlocked']} ids={ach['ids']}")
        n_shelf = await page.eval_on_selector_all('#badge-shelf button', 'els => els.length')
        shelf_txt = (await page.inner_text('#lobby-ach-count')).strip()
        check('BARU24 rak lencana lobby tampil (10 slot)', n_shelf == 10 and '/' in shelf_txt, f'n={n_shelf} count={shelf_txt}')
        unlocked = await page.evaluate('() => window.PC_UNLOCKED_COUNT()')
        total = await page.evaluate('() => window.PC_UNLOCK_TOTAL()')
        check('BARU25 unlock bertahap: hari2 < total &55 id terpetakan', (0 < unlocked < total) and total == 55, f'unlocked={unlocked} total={total}')
        await page.evaluate("() => window.openModal('modal-recipes')")
        await page.wait_for_selector('#modal-recipes:not(.hidden)', timeout=3000)
        n_lock = await page.eval_on_selector_all('#recipes-list .recipe-lock', 'els => els.length')
        n_cards = await page.eval_on_selector_all('#recipes-list > div', 'els => els.length')
        check('BARU26 buku resep: item terkunci 🔒 Hari X tampil', n_lock >= 1 and n_cards == 55, f'lock={n_lock} cards={n_cards}')
        await page.evaluate("() => window.closeModal('modal-recipes')")

        # ---------- FASE0 BARU31: sinkron multi-tab via event storage ----------
        await page.evaluate("""() => {
            const key = (window.PC_SESSION_KEY && window.PC_SESSION_KEY())
                ? 'pc_udata_' + window.PC_SESSION_KEY()
                : Object.keys(localStorage).find(k => k.startsWith('pc_udata_'));
            const data = JSON.parse(localStorage.getItem(key));
            data.profile.baristaName = 'Bro Dari Tab Lain';
            data.updatedAt = Date.now() + 99999;
            const newValue = JSON.stringify(data);
            localStorage.setItem(key, newValue);
            window.dispatchEvent(new StorageEvent('storage', { key, newValue, storageArea: localStorage }));
        }""")
        await page.wait_for_timeout(250)
        sync_name = (await page.inner_text('#lobby-barista-name')).strip()
        check('BARU31 event storage dari tab lain diterapkan',
              sync_name == 'Bro Dari Tab Lain', sync_name)

        # ---------- BARU: dukungan semua ukuran layar HP ----------
        # termasuk simulasi notch/dynamic island (safe-top47px) & home indicator (34px)
        for vw, vh, dev in [(320, 568, 'iPhone8-SE'), (390, 844, 'iPhone13-notch'), (430, 932, 'ProMax')]:
            ctx2 = await browser.new_context(viewport={'width': vw, 'height': vh})
            await ctx2.add_init_script("""
                (function () {
                    const t0 = performance.now();
                    const orig = window.requestAnimationFrame.bind(window);
                    window.requestAnimationFrame = cb => orig(ts => cb(t0 + (ts - t0) * 10));
                })();
            """)
            pg2 = await ctx2.new_page()
            pg2.on('pageerror', lambda e: js_errors.append(str(e)))
            await pg2.goto(f'http://127.0.0.1:{PORT}/')
            await pg2.wait_for_selector('#screen-title', state='visible', timeout=15000)
            # simulasi notch + home indicator
            await pg2.add_style_tag(content='.safe-top{padding-top:47px!important}.safe-bottom{padding-bottom:34px!important}')
            await pg2.click('#title-auth-actions button:has-text("Daftar Baru")')
            await pg2.wait_for_selector('#form-register', state='visible')
            ts2 = str(int(__import__('time').time() * 1000)) + str(vw)
            await pg2.fill('#reg-name', 'Tester HP')
            await pg2.fill('#reg-email', f'dev{ts2}@mail.com')
            await pg2.fill('#reg-password', 'rahasia123')
            await pg2.fill('#reg-password-confirm', 'rahasia123')
            await pg2.click('#btn-submit-register')
            await pg2.wait_for_selector('#screen-lobby', state='visible', timeout=15000)
            await pg2.click('button:has-text("BUKA COUNTER")')
            await pg2.wait_for_selector('#screen-game', state='visible')
            # tunggu panduan hari-1 tampil (banner) supaya cek tumpang tindih berarti
            try:
                await pg2.wait_for_selector('#tutorial-banner:not(.hidden)', timeout=8000)
            except Exception:
                pass
            await pg2.wait_for_timeout(300)
            m = await pg2.evaluate("""() => {
                const shell = document.getElementById('app').getBoundingClientRect();
                const serve = document.getElementById('btn-serve').getBoundingClientRect();
                const banner = document.getElementById('tutorial-banner');
                const label = document.getElementById('hud-diff-label');
                const b = (banner && !banner.classList.contains('hidden')) ? banner.getBoundingClientRect() : null;
                const l = label ? label.getBoundingClientRect() : null;
                return {
                    band: Math.round(window.innerHeight - shell.bottom),
                    serveOk: serve.bottom <= window.innerHeight + 1 && serve.top >= -1,
                    hScroll: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                    clash: (b && l) ? ((b.bottom - l.top) > 0 ? 1 : 0) : 0
                };
            }""")
            check(f'BARU21 {dev}: layar penuh tanpa band hitam', abs(m['band']) <= 2, str(m))
            check(f'BARU21 {dev}: tombol Sajikan tidak terpotong', m['serveOk'], str(m))
            check(f'BARU21 {dev}: tanpa scroll horizontal', m['hScroll'] <= 1, str(m))
            check(f'BARU21 {dev}: label tidak tertutup banner', m['clash'] == 0, str(m))
            await ctx2.close()

        # ---------- tidak ada error JS ----------
        real_errors = [e for e in js_errors if 'firebase' not in e.lower() and 'gstatic' not in e.lower()]
        check('LAMA15 nol error JS', len(real_errors) == 0, ' | '.join(real_errors[:4]))

        await browser.close()
    httpd.shutdown()

    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    print(f'\n=== HASIL: {passed}/{total} LULUS ===')
    sys.exit(0 if passed == total else 1)

asyncio.run(main())
