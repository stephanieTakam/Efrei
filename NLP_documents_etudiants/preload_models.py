"""Précharger les checkpoints publics. À lancer sur une machine connectée."""
from transformers import AutoTokenizer, AutoModel
from sentence_transformers import SentenceTransformer
name='camembert-base'
AutoTokenizer.from_pretrained(name,use_fast=True)
AutoModel.from_pretrained(name)
SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2',device='cpu')
print('Checkpoints chargés en cache. Tester TP05 avec RUN_PRETRAINED=True.')
