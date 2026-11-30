exec(open('an.py').read().split("for k in cl")[0])
print(s.groupby(['Sample_time','grp']).size())
print(pd.crosstab(s.Sample_Plate,[s.Sample_time,s.grp]))
print(s.Sample_Group.unique(), s.Gender.value_counts().to_dict())
d['plate']=b.Sample_Plate
for k in cl:
    d['b']=b[k]; d['d']=f[k]-b[k]; d['t']=(d.grp=='F').astype(int); d['age']=d.Age_baseline; d['sex']=d.Gender
    m=smf.ols('d~t+b+age+sex+C(plate)',d).fit(); print(k,'plate-adj diff=%.3f p=%.3f'%(m.params['t'],m.pvalues['t']))
