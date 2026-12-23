"""Solana 1H momentum sprint bot (paper). EMA fast/slow + RSI filter, long/flat."""
def signal(closes):
    if len(closes) < 30: return 0
    def ema(xs,n):
        k=2/(n+1); e=xs[0]
        for x in xs[1:]: e=x*k+e*(1-k)
        return e
    gains=[max(closes[i]-closes[i-1],0) for i in range(-14,0)]
    losses=[max(closes[i-1]-closes[i],0) for i in range(-14,0)]
    rsi=100-100/(1+(sum(gains)/14)/max(sum(losses)/14,1e-9))
    return 1 if ema(closes,8)>ema(closes,21) and rsi<72 else 0
