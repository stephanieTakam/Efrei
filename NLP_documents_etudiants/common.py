"""Helpers shared by the five EPITA labs. No external downloads on import."""
from pathlib import Path
import html, re, unicodedata, time
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, accuracy_score
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.metrics.pairwise import cosine_similarity
from html.parser import HTMLParser

class _TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self, data): self.parts.append(data)
    def handle_starttag(self, tag, attrs):
        if tag in {'p','br','div','li'}: self.parts.append(' ')
    def handle_endtag(self, tag):
        if tag in {'p','div','li'}: self.parts.append(' ')

def clean_text(text):
    """Minimal technical cleaning. Preserve casing, negation, punctuation and emoji."""
    if not isinstance(text,str): return ''
    # Parse HTML first (HTMLParser decodes entities). A second unescape would alter literal text.
    parser=_TextParser(); parser.feed(text); parser.close()
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC',''.join(parser.parts))).strip()

def mask_ref(text):
    return re.sub(r'\bDS\d{6}\b',' REF ',text,flags=re.I)

def root_dir():
    for p in (Path.cwd(),*Path.cwd().parents):
        if (p/'data'/'tickets.csv').exists():return p
    raise FileNotFoundError('Exécuter depuis le dossier EPITA_NLP_TP ou un de ses sous-dossiers.')

def load_tickets():
    df=pd.read_csv(root_dir()/'data'/'tickets.csv')
    assert df.id.is_unique and not df.text.isna().any() and not df.label.isna().any()
    assert df.groupby('family').split.nunique().max()==1
    return df

def splits(df):
    return tuple(df.loc[df.split==s].reset_index(drop=True) for s in ('train','validation','test'))

def metrics(y,p):
    return {'accuracy':accuracy_score(y,p),'f1_macro':f1_score(y,p,average='macro',zero_division=0)}

def new_classifier(): return LogisticRegression(C=1,max_iter=1500,random_state=42)

def lexical_baseline(train,val,text_col='text',**kwargs):
    opt={'min_df':2,'ngram_range':(1,2),'sublinear_tf':False};opt.update(kwargs)
    m=make_pipeline(TfidfVectorizer(**opt),new_classifier())
    t=time.perf_counter();m.fit(train[text_col],train.label); train_s=time.perf_counter()-t
    t=time.perf_counter();p=m.predict(val[text_col]); pred_s=time.perf_counter()-t
    return m, p, {**metrics(val.label,p),'vocab':len(m[0].vocabulary_),'fit_s':train_s,'predict_s':pred_s}

def triplet_scores(a,p,n):
    """Rows correspond to aligned anchor, positive, hard-negative triples."""
    def pair_cos(x,y):
        # sklearn handles sparse and dense inputs; 24 rows -> tiny matrix.
        return np.diag(cosine_similarity(x,y))
    pos,neg=pair_cos(a,p),pair_cos(a,n)
    return pd.DataFrame({'cos_pos':pos,'cos_neg':neg,'margin':pos-neg,'success':pos>neg})
