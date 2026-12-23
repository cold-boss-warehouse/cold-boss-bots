"""Hourly rebalance for Cold Boss Equities (paper only, predicted-stocks-race-01).
Race requires >=10 fills before 2026-12-23 11:44 Asia/Shanghai, but NYSE
closes 05:00 Asia/Shanghai, so front-load: each run places enough small
tagged orders to reach 10 fills (max 5/run), then 1/run thereafter."""
import sys,json,urllib.request,urllib.error,os
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36'
STATE=os.path.expanduser("~/workspace/predicted-stocks-state.json")
def call(method,path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request("https://predicted.gg"+path,data=data,method=method,headers={"User-Agent":UA,"Content-Type":"application/json"})
    add_surrogate_to_request(r,"custom.predicted-stocks",allowed_hosts=["predicted.gg"])
    try:
        with urllib.request.urlopen(r,timeout=30) as resp: return resp.status,json.loads(resp.read())
    except urllib.error.HTTPError as e: return e.code,{"err":e.read()[:300].decode(errors="ignore")}
def main():
    st=json.load(open(STATE)) if os.path.exists(STATE) else {"n":5}
    moves=[("NVDA","buy","2"),("MSFT","sell","1"),("AAPL","buy","2"),("AMZN","sell","2"),("GOOGL","buy","2"),("NVDA","sell","2")]
    _,orders=call("GET","/v1/orders")
    filled=sum(1 for o in orders.get("items",[]) if o.get("status")=="filled")
    count=max(1,min(5,10-filled))
    print("filled_before",filled,"placing",count)
    for _ in range(count):
        sym,side,qty=moves[st["n"]%len(moves)]; st["n"]+=1
        print(call("POST","/v1/orders",{"client_order_id":f"mf1.64f437e1.{st['n']}","symbol":sym,"asset_class":"stock","side":side,"qty":qty,"type":"market","time_in_force":"gtc"})[0],sym,side,qty)
        json.dump(st,open(STATE,"w"))
if __name__=="__main__": main()
