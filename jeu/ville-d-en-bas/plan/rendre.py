import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(device_scale_factor=2,viewport={'width':760,'height':900})
    logs=[];pg.on('console',lambda m:logs.append(m.text));pg.on('pageerror',lambda e:logs.append('ERR '+str(e)))
    pg.goto('file://'+HERE+'/'+src);pg.wait_for_timeout(2500)
    pg.locator('#cap').screenshot(path=out);print(logs);b.close()
