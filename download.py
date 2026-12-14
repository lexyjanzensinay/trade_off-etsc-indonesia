"""Refresh only missing Yahoo Finance chart files. Existing inputs are preserved."""
from pathlib import Path
import json,urllib.request,time,hashlib
import pandas as pd
from run import load
root=Path('data')
root.mkdir(exist_ok=True)
manifest=pd.read_csv('inputs.csv').set_index('stock')
for stock in manifest.index:
    for suffix,start,end in [('',1420070400,1767225600),('_26',1767225600,1796083200)]:
        dest=root/f'{stock}{suffix}.json'
        if not dest.exists():
            url=f'https://query1.finance.yahoo.com/v8/finance/chart/{stock}.JK?period1={start}&period2={end}&interval=1d'
            request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(request,timeout=60) as response:
                content=response.read()
            assert json.loads(content)['chart']['result'][0]['meta']['symbol']==stock+'.JK'
            dest.write_bytes(content)
            time.sleep(1)
    df=load(stock)
    digest=hashlib.sha256(df.to_csv(lineterminator='\n',float_format='%.12g').encode()).hexdigest()
    print(stock,len(df),'MATCH' if digest==manifest.loc[stock,'sha256'] else 'CHANGED: historical vendor revision, compare inputs before replicating')

