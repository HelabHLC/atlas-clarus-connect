import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

OLD = ["atlasClarusPalettesV3", "atlasClarusPalettesV2", "atlasClarusSharedPaletteV1"]
NEW = "atlasClarusYamatoCI04BPalettesV3"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--html",type=Path,required=True)
    a=p.parse_args()
    html=a.html.read_bytes()
    origin="https://same-origin.test"
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        ctx=browser.new_context()
        # Route everything locally; no real website or user data is touched.
        def intercept(route):
            if route.request.url == origin+"/production":
                route.fulfill(status=200,content_type="text/html",body="<title>Production fixture</title>")
            elif route.request.url == origin+"/yamato-preview":
                route.fulfill(status=200,content_type="text/html",body=html)
            else:
                route.abort()
        ctx.route("**/*",intercept)
        page=ctx.new_page()
        page.goto(origin+"/production")
        page.evaluate("(keys)=>keys.forEach(k=>localStorage.setItem(k,'synthetic-sentinel-'+k))",OLD)
        ctx.add_init_script("""(() => {
          window.storageTrace=[];
          for (const name of ['getItem','setItem','removeItem','clear']) {
            const original=Storage.prototype[name];
            Storage.prototype[name]=function(...args) {
              window.storageTrace.push([name,args[0]??null]);
              return original.apply(this,args);
            };
          }
        })()""")
        page.goto(origin+"/yamato-preview")
        expect(page.locator("#palette-count")).to_have_text("0")
        page.locator("a.brand").click()
        page.locator('#home a[href="#library"]').click()
        page.locator("#library-view").select_option("core")
        page.locator("#search").fill("H130_L045_C055")
        page.locator("#colour-grid button").filter(has_text="H130_L045_C055").click()
        page.locator("#selection [data-add-palette]").click()
        expect(page.locator("#palette-count")).to_have_text("1")
        trace=page.evaluate("window.storageTrace")
        assert not any(key in OLD or method=="clear" for method,key in trace),trace
        assert ["setItem",NEW] in trace,trace
        state=page.evaluate("(key)=>localStorage.getItem(key)",NEW)
        assert state and json.loads(state)["master_sha256"]=="8283ab91b10f89ac758d09ecf5fb4d6343536600a06dd468b1cc1ecf4ec747c4"
        page.reload()
        expect(page.locator("#palette-count")).to_have_text("1")
        trace=page.evaluate("window.storageTrace")
        assert not any(key in OLD or method=="clear" for method,key in trace),trace
        page.goto(origin+"/production")
        assert page.evaluate("(keys)=>keys.every(k=>localStorage.getItem(k)==='synthetic-sentinel-'+k)",OLD)
        assert page.evaluate("(key)=>localStorage.getItem(key)",NEW)==state
        browser.close()
    print("PASS: real Chromium same-origin synthetic fixture; no production key reads/writes; Yamato persistence and reload; all three sentinel keys unchanged")
if __name__=="__main__":
    main()
