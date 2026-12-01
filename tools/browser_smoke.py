"""Optional real-browser UX smoke test. Requires Selenium and Firefox; no live data used."""
import os,sys,tempfile,threading,time,json,urllib.request,http.cookiejar
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 from selenium import webdriver
 from selenium.webdriver.common.by import By
 from selenium.webdriver.common.keys import Keys
 from selenium.webdriver.support.ui import WebDriverWait
 from selenium.webdriver.support import expected_conditions as EC
 from selenium.webdriver.common.action_chains import ActionChains
 with tempfile.TemporaryDirectory(prefix='csc101-browser-') as folder:
  os.environ['CSC_DATA_DIR']=folder
  os.environ.setdefault('SE_CACHE_PATH','/tmp/csc101-selenium-cache')
  os.environ.setdefault('SE_AVOID_STATS','true')
  sys.path.insert(0,str(ROOT/'app'));import server
  class Quiet(server.Handler):
   def log_message(self,*args):pass
  httpd=server.ThreadingHTTPServer(('127.0.0.1',0),Quiet);thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
  base=f'http://127.0.0.1:{httpd.server_port}'
  options=webdriver.FirefoxOptions();options.add_argument('-headless');options.binary_location='/usr/bin/firefox'
  options.set_preference('browser.shell.checkDefaultBrowser',False)
  driver=None
  try:
   print('Launching Firefox',flush=True)
   driver=webdriver.Firefox(options=options);driver.set_window_size(1500,1000);driver.set_page_load_timeout(20);wait=WebDriverWait(driver,12)
   def element(id):return driver.find_element(By.ID,id)
   def shown(id):return wait.until(lambda d:element(id).is_displayed())
   def click_case(id):
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR,f'[data-level="{id}"]'))).click()
    wait.until(lambda d:d.execute_script("return document.querySelector('#case-dialog').open"))
   def command(value):
    field=element('terminal-command');field.send_keys(value,Keys.ENTER)
    wait.until(lambda d:not element('terminal-command').get_attribute('disabled'))
   def ctrl(letter):ActionChains(driver).key_down(Keys.CONTROL).send_keys(letter).key_up(Keys.CONTROL).perform()
   driver.get(base+'/');shown('tryout-card');assert not element('competition-card').is_displayed()
   assert driver.find_element(By.CSS_SELECTOR,'[data-nav=investigation]').text=='Tryout'
   assert driver.execute_script("return document.querySelectorAll('.game-switch').length")==0
   assert 'always open' not in driver.find_element(By.TAG_NAME,'body').text.lower()
   assert 'CSC101 CASE FILE' in driver.find_element(By.CLASS_NAME,'paper-strip').text
   element('tryout-display').send_keys('Browser Detective');element('tryout-form').submit();shown('game')
   wait.until(lambda d:len(d.find_elements(By.CSS_SELECTOR,'[data-level]'))==12)
   assert driver.execute_script("const e=document.querySelector('#map-viewport');return e.scrollHeight===e.clientHeight&&e.scrollWidth===e.clientWidth")
   assert driver.execute_script('return document.documentElement.scrollHeight<=innerHeight+1')
   click_case('t-linux-02');command('pwd');command('cd evidence');command('cat welcome.txt')
   wait.until(lambda d:'Welcome, investigator' in element('terminal-history').text)
   assert '/campus/evidence' in element('terminal-prompt').text
   element('terminal-command').send_keys(Keys.ARROW_UP);assert element('terminal-command').get_attribute('value')=='cat welcome.txt';element('terminal-command').clear()
   element('terminal-command').send_keys('cat wel',Keys.TAB);assert 'welcome.txt' in element('terminal-command').get_attribute('value')
   element('terminal-command').clear();element('submit').click();shown('success-dialog');assert '+50 points' in element('success-points').text
   element('success-map').click();wait.until(lambda d:not d.execute_script("return document.querySelector('#case-dialog').open"))
   print('Terminal Enter/history/Tab/directory/submission/celebration verified',flush=True)
   click_case('t-shell-01');area=element('sql');area.send_keys('badge=Rookie\necho "Investigator: $badge"')
   driver.execute_script("window.__qaFetch=[];const original=window.fetch;window.fetch=async(...args)=>{const response=await original(...args);response.clone().text().then(text=>window.__qaFetch.push({path:args[0],status:response.status,text:text.slice(0,300)}));return response;};")
   ctrl('o');shown('nano-write-form');element('nano-filename').send_keys(Keys.ENTER)
   wait.until(lambda d:'Wrote' in element('nano-status').text)
   saved=driver.execute_async_script("const done=arguments[arguments.length-1];fetch('/api/state',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({game:'tryout'})}).then(r=>r.json()).then(value=>done(value.levels.find(l=>l.id==='t-shell-01').saved_script));")
   assert 'badge=Rookie' in saved
   area.click();ctrl('t');wait.until(lambda d:'Investigator: Rookie' in element('results').text)
   driver.save_screenshot('/tmp/csc101-nano-ux.png')
   element('submit').click();shown('success-dialog');element('success-map').click()
   print('Nano write/run and completion dialog verified',flush=True)
   click_case('t-sql-01');element('sql').send_keys('SELECT report_id FROM reports;')
   opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   def post(path,data):
    request=urllib.request.Request(base+'/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with opener.open(request) as response:return json.load(response)
   post('admin/login',{'admin':server.ADMIN});post('admin/action',{'game':'competition','action':'start'})
   wait.until(lambda d:d.execute_script("return document.body.dataset.game==='competition'"))
   assert not driver.execute_script("return document.querySelector('#case-dialog').open")
   assert driver.execute_script("return sessionStorage.getItem('tryout:t-sql-01:draft')").startswith('SELECT report_id')
   driver.get(base+'/');shown('competition-card');assert not element('tryout-card').is_displayed();shown('registration')
   assert driver.find_element(By.CSS_SELECTOR,'[data-nav=investigation]').text=='Investigation'
   form=element('join');form.find_element(By.NAME,'id').send_keys('SC/2024/14250');form.find_element(By.NAME,'name').send_keys('Browser Student');form.find_element(By.NAME,'display').send_keys('Browser Detective');form.submit()
   shown('game');wait.until(lambda d:len(d.find_elements(By.CSS_SELECTOR,'[data-level]'))==36)
   driver.save_screenshot('/tmp/csc101-campus-ux.png')
   click_case('c-sql-01');assert element('leveltitle').is_displayed();element('case-back').click()
   print('Live phase switch, draft preservation, registration and 36-pin campus map verified',flush=True)
  except Exception:
   if driver:
    driver.save_screenshot('/tmp/csc101-browser-failure.png')
    print(driver.execute_script("return {status:document.querySelector('#nano-status')?.textContent,filename:document.querySelector('#nano-filename')?.value,form:document.querySelector('#nano-write-form')?.hidden,requests:window.__qaFetch?.slice(-8)}"),flush=True)
   raise
  finally:
   if driver:driver.quit()
   httpd.shutdown();httpd.server_close();thread.join()
if __name__=='__main__':main()
