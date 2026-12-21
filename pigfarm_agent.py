# -*- coding: utf-8 -*-
r"""養豬企劃主程式 v5：自動清糞便 + 沒飼料自動補雜糧
補飼料冷卻 20 秒、每次隨機拖到不同位置、寫入 pigfarm.log。
隨機位置會避開畫面中央的放置圓圈，拖完還會截圖確認飼料真的離開圓圈；
如果還卡在圓圈裡（或購買視窗沒關），會自動再處理，最多重試 3 次。
糞便被欄杆遮住一半時，改用只含糞便尖端的小模板再找一次（v4 的上半部模板
太高，遮到一半時分數會掉到門檻下）；搜尋範圍也延伸到下方欄杆附近。
用法：.venv_yolo\Scripts\python.exe main.py
每 10 秒檢查一次，Ctrl+C 結束。
"""
import base64, os, random, shutil, subprocess, time
import cv2, numpy as np
ADB_CANDIDATES=[r"C:\LDPlayer\LDPlayer9\adb.exe",r"D:\leidian\LDPlayer9\adb.exe",r"C:\leidian\LDPlayer9\adb.exe",r"D:\LDPlayer\LDPlayer9\adb.exe",r"E:\LDPlayer\LDPlayer9\adb.exe",r"E:\leidian\LDPlayer9\adb.exe",r"C:\Program Files\LDPlayer\LDPlayer9\adb.exe",r"C:\Program Files (x86)\LDPlayer\LDPlayer9\adb.exe",r"C:\LDPlayer\LDPlayer14\adb.exe",r"D:\LDPlayer\LDPlayer14\adb.exe",r"C:\leidian\LDPlayer14\adb.exe",r"D:\leidian\LDPlayer14\adb.exe"]
POOP_B64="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"
POOP_TIP_B64="iVBORw0KGgoAAAANSUhEUgAAACAAAAAUCAIAAABj86gYAAADzElEQVR4nI1U224bNxScOSRX0kpyZDlOmqQxErQo+tC+9Rf6O/20/kofm6IJUtiB7SaKY+uyWu2SnD6sZCtOC/RgsSB4mTmHM4f89ZefRYkAIdOH681sHv++aqIyiMLhKOShw0aYZyyztQAIM45K9/xx//HDcDzp3Syb39+uLj5EfBGeAkAAglar+PfHzWKdcxbJgjryOvRyhiExEHsxLzJrMAvLKr0+W5M08viwmBys318lo2+j7hEQACABs09N27DZiIQnpgHTION2a2ka9lFnnTe2zEhiTHp9WoGl9/zxm8nhuHj117qqVDf5cwIKQkpKkVWdQThiZDoOGQDUVdilgdLhxSBftm7WIgMx6c3p2jmOS//88fBwXJxebl69rW7rsO52AFzMNotVUhaEQByGLeLdf1dpIJ718qNCHgIQk84u6t/+uAYwHISXzwbfvyz7hW0Jbk9+vGk2TQZQGB54lCZgL/d70gFPe3ns5AgA1TqlaPNVS6JfuJOvej/9MJxO2CvMd8nN5o3ElDOAQJQm7kP/G00gTvp6W2slZmGxyqcX9ckTHAzDqAyjMpA4f7/xnUfrTZaQASN6pp7pv9D3iUuHBwFtRJOxqtPZZTNfpcmBfXcy9o5PH5b9wnkRolZ1jJIAT/WsK1wABHGfiXc03XBkmkMNmJLmq7iqU1X7RXX17dejB6MwPej5DM2u60Wd2iRBJLa+5P3sb8fco3H22Z6UdHXTbho3CO2iio8Oe/5m3Xy4iXWjmHOGMpQB8DOFyTu+/SuKwjyyAbslRwhIwrJKf55WT457VZ389TLN5m2WMiSiEWopAQ4AhD1ocItOkEQEFy2vWm4EAIVhZBIwT4xCTDq7rNd18O9mdZJECchQFuaJLmHqM4nuu6XpnpUMZOG8sVlkEjs9hqbnfRWmdxt737Drs9l165uYRQgqTFFsoTrjouGH1k2CAIy83I4pAktxnbkWAWon2NDhYaHSicBJL08c39S2yQDgEwVg7DV0mkc1mSAktMDHFiI+5c4xpAGASAmyW10w9npSaOq3fnPEgdeLXj7bWJXRTeuw0IAqPYYJ14nrjK3aQNL2OWLeabBlRN8wDZoGDXctjR3HJEjI5w09oNKrbwqGAAXTwLPKWCY0Ow+1oABvCAZn6huHpr5XYSxNfYPtWxUA4IlJUC16GY6CHNUV3NEMgTIjdgJSERIQjN7gDH1D32lgJHUfeC8CcRTkPTX2cgR2hXdrEwdSnfHNQNAoEmY0iiC+yPrLKE1+4GW8a6Xu4J1BtzdO2850G8n/gd7FPyUYHalu1NW4AAAAAElFTkSuQmCC"
FEED_B64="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"
CHECK_SECONDS=10
FEED_COOLDOWN_SECONDS=20
LOG_FILE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"pigfarm.log")
def find_adb():
    for p in ADB_CANDIDATES:
        if os.path.isfile(p): return p
    # 自動搜尋各磁碟常見安裝位置
    import glob
    for drive in "CDEFG":
        for pat in (drive+r":\*\LDPlayer*\adb.exe",drive+r":\*\*\LDPlayer*\adb.exe",drive+r":\LDPlayer*\adb.exe",drive+r":\*\leidian*\adb.exe"):
            hits=glob.glob(pat)
            if hits: return hits[0]
    return shutil.which("adb")
def log(*args):
    line=time.strftime("%Y-%m-%d %H:%M:%S")+" "+" ".join(str(a) for a in args)
    print(line,flush=True)
    try:
        with open(LOG_FILE,"a",encoding="utf-8") as f: f.write(line+"\n")
    except OSError:
        pass
def screenshot(adb):
    r=subprocess.run([adb,"exec-out","screencap","-p"],stdout=subprocess.PIPE)
    return cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
def load(b64): return cv2.imdecode(np.frombuffer(base64.b64decode(b64),np.uint8),cv2.IMREAD_COLOR)
def find_all(img,template,threshold=0.50,y0=450,y1=950):
    region=img[y0:y1,:]
    res=cv2.matchTemplate(region,template,cv2.TM_CCOEFF_NORMED)
    ys,xs=np.where(res>=threshold)
    th,tw=template.shape[:2]; points=[]
    for score,x,y in sorted(zip(res[ys,xs],xs,ys),reverse=True):
        cx,cy=int(x+tw//2),int(y+th//2+y0)
        if all(abs(cx-px)>40 or abs(cy-py)>40 for px,py in points): points.append((cx,cy))
    return points
def tap(adb,x,y,wait=0.6):
    subprocess.run([adb,"shell","input","tap",str(x),str(y)]); time.sleep(wait)
CENTER=(360,640)          # 購買後飼料出現的放置圓圈位置
DIALOG_FEED=(242,485)     # 購買視窗裡飼料圖的位置（視窗沒關時會被誤認成地上的飼料）
def random_feed_target():
    # 每次拖到不同位置，避免豬擋住同一堆飼料造成重複補、越堆越多；
    # 同時離中央圓圈至少 180，避免拖太短、飼料還卡在放置狀態
    while True:
        tx=random.randint(120,600); ty=random.randint(560,880)
        if (tx-CENTER[0])**2+(ty-CENTER[1])**2>=180**2: return tx,ty
def drag_feed(adb):
    tx,ty=random_feed_target()
    log("拖飼料到",tx,ty)
    subprocess.run([adb,"shell","input","swipe",str(CENTER[0]),str(CENTER[1]),str(tx),str(ty),"800"]); time.sleep(1)
def near(point,target,radius):
    return (point[0]-target[0])**2+(point[1]-target[1])**2<=radius**2
def add_feed(adb,feed_t):
    log("沒飼料，補雜糧")
    tap(adb,45,1115,1.2); tap(adb,252,795,1.2)
    drag_feed(adb)
    # 拖完確認：飼料若還在中央圓圈，程式會誤以為地上有飼料、遊戲也卡在放置狀態，要再拖
    for attempt in range(3):
        img=screenshot(adb)
        if img is None: log("放置確認截圖失敗，先照常繼續"); return
        feeds=find_all(img,feed_t)
        if any(near(f,DIALOG_FEED,60) for f in feeds) and not any(near(f,CENTER,70) for f in feeds):
            log("購買視窗好像還開著，再點一次「好」")
            tap(adb,252,795,1.2); drag_feed(adb); continue
        if not any(near(f,CENTER,70) for f in feeds):
            log("飼料放置確認",feeds); return
        log("飼料還在中央圓圈，再拖一次（第",attempt+1,"次重試）")
        drag_feed(adb)
    log("警告：飼料重試 3 次後可能還卡在放置狀態，請看一下遊戲畫面")

# ===== 網頁控制面板伺服器 =====
import json, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PANEL_HTML = '<!DOCTYPE html>\n<html lang="zh-Hant-TW">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>養豬控制面板 PigFarm MIX</title>\n<style>\n:root{--navy:#12263a;--gold:#c6a15b;--gold2:#e6c98c;--bg:#f4f1ea}\n*{box-sizing:border-box}\nbody{margin:0;font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;background:linear-gradient(180deg,#f7f3ec,#efe9dd);color:#1c2430}\nheader{background:linear-gradient(90deg,var(--navy),#1a3a57);color:#f5efe3;padding:22px;text-align:center;border-radius:0 0 22px 22px}\nheader h1{margin:0;letter-spacing:.15em;font-size:1.6rem}\nheader p{color:var(--gold2);margin:6px 0 0}\nmain{max-width:900px;margin:26px auto;padding:0 16px 40px}\n.card{background:#fff;border:1px solid rgba(198,161,91,.35);border-top:4px solid var(--gold);border-radius:18px;box-shadow:0 18px 44px rgba(18,38,58,.10);padding:24px;margin-bottom:20px}\n.row{display:flex;gap:14px;flex-wrap:wrap;align-items:center}\nbutton{background:linear-gradient(90deg,var(--navy),#1a3a57);color:var(--gold2);border:1px solid var(--gold);border-radius:999px;padding:14px 34px;font-size:1.1rem;font-weight:700;letter-spacing:.15em;cursor:pointer}\nbutton:hover{filter:brightness(1.25)}\nbutton.stop{background:#fff;color:var(--navy)}\n.stat{flex:1;min-width:140px;text-align:center;background:#fffdf8;border:1px solid #e7ddc9;border-radius:14px;padding:16px}\n.stat b{display:block;font-size:1.8rem;color:var(--navy)}\n#shot{width:100%;max-width:360px;display:block;margin:0 auto;border-radius:14px;border:1px solid rgba(198,161,91,.4)}\npre{background:var(--navy);color:#e9dfc9;border-radius:14px;padding:16px;overflow:auto;font-size:.85rem;line-height:1.6;max-height:300px}\n.warn{color:#9a7b3f;font-weight:700}\n</style>\n</head>\n<body>\n<header><h1>🐷 養豬控制面板</h1><p>PigFarm MIX 自動清糞便＋補飼料</p></header>\n<main>\n<div class="card">\n<div class="row">\n<button id="start">▶ 開始</button>\n<button id="stop" class="stop">■ 停止</button>\n<span id="conn" class="warn">連線檢查中…</span>\n</div>\n</div>\n<div class="card"><div class="row">\n<div class="stat">狀態<b id="running">-</b></div>\n<div class="stat">糞便<b id="poops">-</b></div>\n<div class="stat">飼料<b id="feeds">-</b></div>\n<div class="stat">最後檢查<b id="last">-</b></div>\n</div></div>\n<div class="card"><h2>遊戲畫面</h2><img id="shot" alt="雷電模擬器畫面"></div>\n<div class="card"><h2>紀錄</h2><pre id="log">載入中…</pre></div>\n</main>\n<script>\nconst API = location.protocol.startsWith(\'http\') && location.hostname === \'127.0.0.1\' ? \'\' : \'http://127.0.0.1:8765\';\nasync function post(p){try{await fetch(API+p,{method:\'POST\'})}catch(e){alert(\'連不到本機程式，請先在電腦跑 server.py\')}refresh()}\ndocument.getElementById(\'start\').onclick=()=>post(\'/api/start\');\ndocument.getElementById(\'stop\').onclick=()=>post(\'/api/stop\');\nasync function refresh(){\n  try{\n    const s=await (await fetch(API+\'/api/status\')).json();\n    document.getElementById(\'conn\').textContent=\'已連上本機程式\';\n    document.getElementById(\'running\').textContent=s.running?\'執行中\':\'已停止\';\n    document.getElementById(\'poops\').textContent=s.poops??\'-\';\n    document.getElementById(\'feeds\').textContent=s.feeds??\'-\';\n    document.getElementById(\'last\').textContent=s.last||\'-\';\n    const l=await (await fetch(API+\'/api/log\')).json();\n    const pre=document.getElementById(\'log\');pre.textContent=l.lines.join(\'\\n\')||\'（還沒有紀錄）\';pre.scrollTop=pre.scrollHeight;\n    document.getElementById(\'shot\').src=API+\'/api/screenshot?t=\'+Date.now();\n  }catch(e){document.getElementById(\'conn\').textContent=\'連不到本機程式：請先在電腦跑 server.py\';}\n}\nrefresh();setInterval(refresh,5000);\n</script>\n</body>\n</html>\n'
state={"running":False,"poops":None,"feeds":None,"last":"","adb":None}
lock=threading.Lock(); stop_flag=threading.Event()
def worker():
    adb=find_adb()
    with lock: state["adb"]=adb
    if not adb:
        log("找不到 adb.exe，請確認雷電有開")
        with lock: state["running"]=False
        return
    poop_t,poop_tip_t,feed_t=load(POOP_B64),load(POOP_TIP_B64),load(FEED_B64)
    log("外掛啟動，每",CHECK_SECONDS,"秒檢查")
    last_feed_add=0.0
    while not stop_flag.is_set():
        img=screenshot(adb)
        if img is None:
            log("截圖失敗"); stop_flag.wait(CHECK_SECONDS); continue
        poops=find_all(img,poop_t,y0=430,y1=1010)
        for x,y in find_all(img,poop_tip_t,threshold=0.50,y0=430,y1=1010):
            if all(abs(x-px)>40 or abs(y-py)>40 for px,py in poops): poops.append((x,y+4))
        log("糞便",len(poops),"坨",poops)
        for x,y in poops:
            if stop_flag.is_set(): break
            tap(adb,x,y)
        img=screenshot(adb)
        feeds=find_all(img,feed_t) if img is not None else []
        log("飼料",len(feeds),"堆",feeds)
        with lock:
            state["poops"]=len(poops); state["feeds"]=len(feeds); state["last"]=time.strftime("%H:%M:%S")
        if not feeds and not stop_flag.is_set():
            wait=FEED_COOLDOWN_SECONDS-(time.time()-last_feed_add)
            if wait>0: log("沒看到飼料，冷卻中，還要等",round(wait),"秒")
            else: add_feed(adb,feed_t); last_feed_add=time.time()
        stop_flag.wait(CHECK_SECONDS)
    log("外掛停止")
    with lock: state["running"]=False
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send_json(self,obj):
        body=json.dumps(obj,ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path in ("/","/index.html"):
            body=PANEL_HTML.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)
        elif self.path=="/api/status":
            with lock: self.send_json(dict(state))
        elif self.path=="/api/log":
            lines=[]
            try:
                with open(LOG_FILE,encoding="utf-8") as f: lines=f.read().splitlines()[-30:]
            except OSError: pass
            self.send_json({"lines":lines})
        elif self.path.startswith("/api/screenshot"):
            adb=find_adb(); img=screenshot(adb) if adb else None
            if img is None: self.send_response(503); self.end_headers(); return
            ok,buf=cv2.imencode(".png",img)
            self.send_response(200); self.send_header("Content-Type","image/png")
            self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(buf.tobytes())
        else: self.send_response(404); self.end_headers()
    def do_POST(self):
        if self.path=="/api/start":
            with lock:
                if not state["running"]:
                    state["running"]=True; stop_flag.clear()
                    threading.Thread(target=worker,daemon=True).start()
            self.send_json({"ok":True})
        elif self.path=="/api/stop":
            stop_flag.set(); self.send_json({"ok":True})
        else: self.send_response(404); self.end_headers()
if __name__=="__main__":
    print("養豬外掛啟動，控制面板 http://127.0.0.1:8765")
    threading.Timer(1.0,lambda: webbrowser.open("http://127.0.0.1:8765")).start()
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
