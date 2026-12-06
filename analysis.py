from pathlib import Path
import numpy as np
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
rng=np.random.default_rng(42)
n=10000
channel=rng.choice(['Organic','Paid search','Referral','Social'],n,p=[.35,.30,.15,.20])
lead=rng.random(n)<pd.Series(channel).map({'Organic':.62,'Paid search':.57,'Referral':.76,'Social':.45}).to_numpy()
start=lead & (rng.random(n)<.70)
verify=start & (rng.random(n)<.72)
fund=verify & (rng.random(n)<.70)
active=fund & (rng.random(n)<.72)
retained=active & (rng.random(n)<.78)
df=pd.DataFrame({'customer_id':range(1,n+1),'channel':channel,'lead':lead.astype(int),'onboarding_started':start.astype(int),'verified':verify.astype(int),'funded':fund.astype(int),'active_30d':active.astype(int),'retained_90d':retained.astype(int)})
cols=list(df.columns[2:])
assert df.customer_id.is_unique and not df.isna().any().any()
assert (np.diff(df[cols].to_numpy(),axis=1)<=0).all()
df.to_csv(P/'customers.csv',index=False)
con=sqlite3.connect(':memory:'); df.to_sql('customers',con,index=False)
queries=(P/'queries.sql').read_text().split(';')
for i,q in enumerate(queries):
 if q.strip(): pd.read_sql_query(q,con).to_csv(P/f'sql_result_{i+1}.csv',index=False)
counts=[n]+df[cols].sum().tolist(); labels=['Visitors','Leads','Started','Verified','Funded','Active 30d','Retained 90d']
funnel=pd.DataFrame({'stage':labels,'count':counts,'previous_stage_conversion':[1]+[b/a for a,b in zip(counts,counts[1:])]})
funnel.to_csv(P/'funnel.csv',index=False)
fig,ax=plt.subplots(figsize=(8,3.8)); ax.barh(labels[::-1],counts[::-1],color='#245b78'); ax.bar_label(ax.containers[0],padding=4); ax.set_xlim(0,11500); ax.set_xlabel('Synthetic customers'); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig(P/'funnel.png',dpi=160); plt.close(fig)
print(funnel.to_string(index=False)); print(pd.read_csv(P/'sql_result_1.csv').to_string(index=False))
