import pandas as pd, numpy as np
from collections import defaultdict, deque
t=pd.read_csv('tx.csv')
t['ts']=pd.to_datetime(t['CreateDate'].str.replace(' - ',' '),format='%m/%d/%Y %H:%M')
t['px']=t['Price'].str.replace(r'[^0-9.\-]','',regex=True).astype(float)
t=t.sort_values('ts',kind='stable')
eq=t[t.SecurityType.isin(['Equities'])]
opens=defaultdict(deque); trips=[]
for _,r in eq.iterrows():
    ty,q,s=r.TransactionType,r.Quantity,r.Symbol
    fx=r.FXRate
    if ty=='Short Proceeds' and q<0: opens[(s,'S')].append([-q,r.px,r.ts,fx])
    elif ty in('Market - Buy',) : opens[(s,'L')].append([q,r.px,r.ts,fx])
    elif ty in('Market - Cover','Stop - Cover'): side='S'
    elif ty in('Market - Sell','Stop - Sell'): side='L'
    else: continue
    if ty in('Market - Cover','Stop - Cover','Market - Sell','Stop - Sell'):
        rem=abs(q); key=(s,side)
        while rem>0 and opens[key]:
            o=opens[key][0]; m=min(rem,o[0])
            sign=1 if side=='L' else -1
            pnl=sign*(r.px-o[1])*m*fx
            trips.append(dict(sym=s,side=side,qty=m,open_px=o[1],close_px=r.px,open=o[2],close=r.ts,notional=o[1]*m*fx,pnl=pnl,ret=sign*(r.px/o[1]-1)))
            o[0]-=m; rem-=m
            if o[0]==0: opens[key].popleft()
tr=pd.DataFrame(trips)
# merge partial fills into positions: same sym, side, close timestamp
g=tr.groupby(['sym','side','close']).agg(open=('open','min'),notional=('notional','sum'),pnl=('pnl','sum'),qty=('qty','sum')).reset_index()
g['ret']=g.pnl/g.notional
g['days']=((g.close-g.open).dt.total_seconds()/86400)
g.to_csv('round_trips.csv',index=False)
sh=g[g.side=='S']
print("Closed positions:",len(g),"| shorts",len(sh),"| longs",(g.side=='L').sum())
print("Open positions left:",{k:sum(x[0] for x in v) for k,v in opens.items() if v})
print(f"Short hit rate {np.mean(sh.ret>0):.1%}; median return {sh.ret.median():.1%}; mean {sh.ret.mean():.1%}")
print(f"Best short {sh.ret.max():.1%}; worst short {sh.ret.min():.1%}")
print(f"Median holding {sh.days.median():.2f} days; % held overnight (>=0.5d) {np.mean(sh.days>=0.5):.0%}")
print(f"Total short P&L ${sh.pnl.sum():,.0f}; long P&L ${g[g.side=='L'].pnl.sum():,.0f}")
print("\nWorst 5 shorts:\n",sh.nsmallest(5,'ret')[['sym','open','close','notional','ret','pnl']].to_string())
print("\nBest 5 shorts by $:\n",sh.nlargest(5,'pnl')[['sym','open','close','notional','ret','pnl']].to_string())
print("\nLargest positions:\n",g.nlargest(5,'notional')[['sym','side','open','notional','ret','pnl']].to_string())
