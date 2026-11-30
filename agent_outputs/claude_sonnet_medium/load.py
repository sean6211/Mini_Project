import pandas as pd, numpy as np
b=pd.read_csv('Dataset/methylation_betas.gz',sep='\t',index_col=0)
b=b.astype('float32'); b.to_pickle('/tmp/b.pkl'); print(b.shape, b.isna().sum().sum())
