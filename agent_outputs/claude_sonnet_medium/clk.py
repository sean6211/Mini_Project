import pandas as pd, numpy as np, pyaging as pya, warnings
warnings.filterwarnings('ignore')
b=pd.read_pickle('/tmp/b.pkl')
df=b.T.astype('float64')
ad=pya.preprocess.df_to_adata(df,metadata_cols=None,imputer_strategy='median',verbose=False)
ms=['Horvath2013','Hannum','DNAmPhenoAge','DunedinPACE','DNAmTL','ZhangMortality']
pya.pred.predict_age(ad,ms,verbose=False)
ad.obs.to_csv('/tmp/clocks.csv'); print(ad.obs.head())
