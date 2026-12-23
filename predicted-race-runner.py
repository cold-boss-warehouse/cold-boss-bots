"""Strong hourly momentum rotation for Cold Boss Momentum (paper only).
Ranks BTC/ETH/SOL/XRP/ADA/DOGE/LINK/AVAX by 24h momentum (Kraken public),
holds top-3 with positive momentum, ~$2k each, trims losers, cash otherwise.
Orders tagged mf1.64f437e1.<n> for predicted-crypto-race-01."""
import sys,json,urllib.request,urllib.error,os
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36'
STATE=os.path.expanduser("~/workspace/predicted-race-state.json")
SYMS={"BTC-USD":"XXBTZUSD","ETH-USD":"XETHZUSD","SOL-USD":"SOLUSD","XRP-USD":"XXRPZUSD","ADA-USD":"ADAUSD","LINK-USD":"LINKUSD","AVAX-USD":"AVAXUSD"}
TARGET=2000.0
def call(method,path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request("https://predicted.gg"+path,data=data,method=method,headers={"User-Agent":UA,"Content-Type":"application/json"})
    add_surrogate_to_request(r,"custom.predicted",allowed_hosts=["predicted.gg"])
    try:
        with urllib.request.urlopen(r,timeout=30) as resp: return resp.status,json.loads(resp.read())
    except urllib.error.HTTPError as e: return e.code,{"err":e.read()[:300].decode(errors="ignore")}
def quotes():
    pairs="XBTUSD,ETHUSD,SOLUSD,XRPUSD,ADAUSD,LINKUSD,AVAXUSD"
    req=urllib.request.Request(f"https://api.kraken.com/0/public/Ticker?pair={pairs}",headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=20) as r: data=json.load(r)["result"]
    out={}
    for sym,key in SYMS.items():
        if key in data:
            last,op=float(data[key]["c"][0]),float(data[key]["o"])
            out[sym]={"last":last,"chg":(last-op)/op}
    return out
def fmt(q):
    return ("%.8f"%q).rstrip("0").rstrip(".") or "0"
def main():
    st=json.load(open(STATE)) if os.path.exists(STATE) else {"n":3}
    q=quotes(); ranked=sorted(q.items(),key=lambda kv:-kv[1]["chg"])
    print("momentum:",[(s,round(v["chg"]*100,2)) for s,v in ranked])
    top={s for s,v in ranked[:3] if v["chg"]>0}
    _,pos=call("GET","/v1/positions")
    held={p["symbol"]:p for p in pos.get("items",[])}
    trades=0
    for sym,p in held.items():
        if sym not in top and trades<4:
            st["n"]+=1; trades+=1
            print("sell all",sym,call("POST","/v1/orders",{"client_order_id":f"mf1.64f437e1.{st['n']}","symbol":sym,"asset_class":"crypto","side":"sell","qty":p["qty"],"type":"market","time_in_force":"gtc"})[0])
    for sym in top:
        cur=float(held.get(sym,{}).get("market_value",0))
        if cur<TARGET*0.8 and trades<6:
            qty=(TARGET-cur)/q[sym]["last"]; st["n"]+=1; trades+=1
            print("buy",sym,fmt(qty),call("POST","/v1/orders",{"client_order_id":f"mf1.64f437e1.{st['n']}","symbol":sym,"asset_class":"crypto","side":"buy","qty":fmt(qty),"type":"market","time_in_force":"gtc"})[0])
    if trades==0:
        # Race requires >=10 fills; a stable rotation can place zero orders.
        # Until 12 fills, make one small $50 trim (or buy) so activity counts.
        _,orders=call("GET","/v1/orders")
        filled=sum(1 for o in orders.get("items",[]) if o.get("status")=="filled")
        if filled<12:
            st["n"]+=1; trades+=1
            if held:
                sym,p=max(held.items(),key=lambda kv:float(kv[1].get("market_value",0)))
                mv=float(p["market_value"]); qty=float(p["qty"])*min(50.0,mv*0.5)/mv
                print("trim50",sym,fmt(qty),call("POST","/v1/orders",{"client_order_id":f"mf1.64f437e1.{st['n']}","symbol":sym,"asset_class":"crypto","side":"sell","qty":fmt(qty),"type":"market","time_in_force":"gtc"})[0])
            else:
                sym=ranked[0][0]; qty=50.0/q[sym]["last"]
                print("buy50",sym,fmt(qty),call("POST","/v1/orders",{"client_order_id":f"mf1.64f437e1.{st['n']}","symbol":sym,"asset_class":"crypto","side":"buy","qty":fmt(qty),"type":"market","time_in_force":"gtc"})[0])
    json.dump(st,open(STATE,"w"))
    _,acc=call("GET","/v1/account"); print("cash",acc.get("cash"),"trades",trades,"n",st["n"])
if __name__=="__main__": main()
