from playwright.sync_api import sync_playwright
from catalog import *
import sys
which=sys.argv[1]
if which in ('4','restore') and test!='4':raise SystemExit('Require CAST_TEST=4')
addr=(base/'url.txt').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport=dict(width=1440,height=960));p.set_default_timeout(9000);p.on('pageerror',lambda e:print(str(e),flush=True))
 p.goto(addr+'/#B01');p.wait_for_selector('.portrait')
 ev=p.evaluate
 if which=='restore':
  assert ev("c.voice_id && c.voice_id==c.abc[0]")
  ev("change('cancel')");assert not ev("c.voice_id")
  ev("change('undo')");assert ev('!!c.voice_id')
  ev("change('sync')");p.wait_for_function("async()=> (await req({a:'status'})).job!='工作中'",timeout=90000)
  p.reload();p.wait_for_selector('.portrait');assert ev('!!c.voice_id')
  print('restart undo sync ok')
 elif which=='4':
  for k in ['B01','B02','G01','G02']:
   ev("go(1,'"+k+"')");assert ev("new Set(c.abc).size===3 && c.abc.every(Boolean)");assert ev("$('.portrait').naturalHeight>0")
   for i in '123':
    p.keyboard.press(i);p.wait_for_function('a.currentTime>0 && !a.paused');assert ev('current==c.abc['+str(int(i)-1)+']')
  ev("go(1,'B01');rate=1.2;chain()")
  for i in range(3):p.wait_for_function(f'current==c.abc[{i}] && a.currentTime>0',timeout=25000)
  ev("change('fav',{v:c.abc[0]})");assert ev('S.fav.length>0')
  old=ev('c.abc[2]');ev("change('new',{i:2})");assert ev('c.abc[2]')!=old
  p.keyboard.press('a');p.keyboard.press('Control+s');p.wait_for_function('!!c.voice_id')
  p.reload();p.wait_for_selector('.portrait');assert ev('!!c.voice_id')
  print('12 ok, persisted')
 else:
  for k in ev('Object.keys(C)'):
   ev("go(1,'"+k+"')");p.wait_for_function("$('.portrait').naturalHeight>0")
   if k[0] in 'BG':
    assert ev("new Set(c.abc).size==3 && c.abc.every(Boolean) && document.querySelectorAll('canvas').length===3")
    for i in '123':
     p.keyboard.press(i);p.wait_for_function('a.currentTime>0&&!a.paused')
   else:assert ev('!c.abc.some(Boolean)')
  print('45 photos and 60 plays passed',flush=True)
  for f,j in [('Dashboard','go(0)'),('角色總覽','go(2)'),('B01',"go(1,'B01')"),('G01',"go(1,'G01')"),('音庫','go(6)'),('配對管理','go(10)')]:
   ev(j);p.wait_for_timeout(450);p.screenshot(path='06_Export/Reports/'+f+'.png')
  ev("go(1,'B01')")
 b.close()

