"""Reads the world totals from the ICAC Open Data Dashboard and writes numbers.json for the icac.org homepage.
Stops with an error, and keeps the old file, if the dashboard can't be read or a figure looks wrong."""
import json,os,sys,datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
URL='https://icac.shinyapps.io/ICAC_Open_Data_Dashboaard/'
OUT=Path(__file__).with_name('numbers.json')
ROWS="[...document.querySelectorAll('table.dataTable tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.trim())).filter(c=>/^\\d{4}\\/\\d{4}$/.test(c[0])&&c.length>=12)"
def read():
    proxy=os.environ.get('HTTPS_PROXY')
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',args=['--no-sandbox'],proxy={'server':proxy} if proxy else None)
        g=b.new_page(viewport={'width':1500,'height':1500});g.goto(URL,wait_until='domcontentloaded',timeout=60000)
        g.wait_for_selector('ul.navbar-nav a');g.wait_for_timeout(2500)
        g.locator('a[data-value="Supply & Demand"]').first.click();g.wait_for_function(ROWS+'.length>=2',timeout=60000)
        n=lambda x:float(x.replace(',',''))
        return {c[0]:{'season':c[0][:5]+c[0][7:],'production':n(c[3]),'consumption':n(c[6]),'revised':c[11]} for c in g.evaluate(ROWS)}
def choose(rows,today):
    y=today.year if today.month>=8 else today.year-1   # the cotton season starts on 1 August
    return rows[f'{y}/{y+1}'],rows[f'{y-1}/{y}']
def check(new,old):
    for r in new:
        for k in('production','consumption'):
            if not 15000<r[k]<40000:sys.exit(f'{r["season"]} {k} looks wrong: {r[k]}')
    if old and old['current']['season']==new[0]['season']:
        for k in('production','consumption'):
            if abs(new[0][k]/old['current'][k]-1)>.1:sys.exit(f'{k} changed by more than 10%, please check')
if __name__=='__main__':
    cur,prev=choose(read(),datetime.date.today());old=json.loads(OUT.read_text()) if OUT.exists() else None
    check((cur,prev),old);new={'current':cur,'previous':prev}
    if new==old:print('No change')
    else:OUT.write_text(json.dumps(new,indent=1)+'\n');print('Updated',new)
