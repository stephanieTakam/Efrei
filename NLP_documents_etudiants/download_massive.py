"""Optional external dataset for transfer experiments (not used by the bundled corrections).
Source: AmazonScience/massive, fr-FR. CC BY 4.0, Copyright Amazon.com Inc. or affiliates.
See https://huggingface.co/datasets/AmazonScience/massive and https://github.com/alexa/massive/blob/main/NOTICE.md
"""
from pathlib import Path
import pandas as pd
from datasets import load_dataset
root=Path(__file__).resolve().parent
raw=load_dataset('AmazonScience/massive','fr-FR')
frames=[]
for src,dst in [('train','train'),('validation','validation'),('test','test')]:
    ds=raw[src]
    feature=ds.features['intent']
    rows=[{'id':f'M-{dst}-{i}','text':r['utt'],'label':feature.int2str(r['intent']) if hasattr(feature,'int2str') else str(r['intent']),'split':dst} for i,r in enumerate(ds)]
    frames.append(pd.DataFrame(rows))
df=pd.concat(frames,ignore_index=True)
assert df.id.is_unique
out=root/'data'/'massive_fr.csv';df.to_csv(out,index=False)
print(df.groupby('split').size(),out)
print('Corpus distinct: commandes assistant vocal, pas tickets de transport. Adapter les exercices et contrôler les doublons.')
