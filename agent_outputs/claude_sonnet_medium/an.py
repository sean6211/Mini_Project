import pandas as pd, numpy as np, statsmodels.formula.api as smf
s=pd.read_csv('Dataset/samples.gz',sep='\t',skiprows=7,lineterminator='\n').replace('\r','',regex=True)
s.columns=[c.strip() for c in s.columns]
s['col']=s.Sentrix_ID.astype(str)+'_'+s.Sentrix_Position.str.strip()
s['sub']=s.Sample_ID.str.extract(r'(Subject_\d+)'); s['grp']=s.Sample_Group.str.strip().str[0]  # P / F
s['sub']=s.grp+s['sub']
c=pd.read_csv('/tmp/clocks.csv',index_col=0)
print(s.col.isin(c.index).all(), s.col.duplicated().sum())
s=s.join(c,on='col')
cl=list(c.columns)
b=s[s.Sample_time=='baseline'].set_index('sub'); f=s[s.Sample_time=='fup'].set_index('sub')
d=b[['grp','Age_baseline','Gender','Sample_plate' if 'Sample_plate' in b else 'Sample_Plate']].copy()
print(len(d), d.grp.value_counts().to_dict(), (b.Age_baseline.groupby(b.grp).mean()).to_dict())
for k in cl:
    d['b']=b[k]; d['d']=f[k]-b[k]
    d['t']=(d.grp=='F').astype(int); d['age']=d.Age_baseline; d['sex']=d.Gender
    m=smf.ols('d~t+b+age+sex',d).fit()
    print(k,'meanΔ P=%.3f F=%.3f'%(d.d[d.grp=='P'].mean(),d.d[d.grp=='F'].mean()),'diff=%.3f p=%.3f'%(m.params['t'],m.pvalues['t']))
