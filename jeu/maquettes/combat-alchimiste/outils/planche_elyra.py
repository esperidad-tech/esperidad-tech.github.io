# Fabrique les deux images de la planche des golems d'Elyra (pour la validation de Romain)
import asyncio, sys, pathlib
from playwright.async_api import async_playwright
ICI = pathlib.Path(__file__).resolve().parent
SORTIE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ICI)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await b.new_page(); erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and erreurs.append(m.text))
        await pg.goto((ICI / 'planche-elyra.html').as_uri()); await pg.wait_for_function("document.title==='pret'", timeout=20000)
        for nom, fic in [('c', 'planche-temple.jpg'), ('c2', 'planche-temple-boss.jpg'), ('f', 'planche-fiches.jpg')]:
            data = await pg.evaluate(f"document.getElementById('{nom}').toDataURL('image/jpeg', .9)")
            import base64; (SORTIE / fic).write_bytes(base64.b64decode(data.split(',')[1]))
        print('erreurs:', erreurs); await b.close()
asyncio.run(main())
