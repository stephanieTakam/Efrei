# EPITA · Introduction au NLP — 5 cours-TP

**M1 Data Engineering · 2026–2027**

Parcours : audit / preprocessing → vectorisation lexicale → similarité → embeddings statiques → embeddings contextuels et sentence embeddings. Lire les PDF en parallèle des notebooks. Chaque PDF contient de la théorie, des exemples et les exercices numérotés qui correspondent aux cellules du notebook.

## Installation (à effectuer avant le cours)

Python 3.10 ou 3.11 conseillé ; ouvrir le terminal dans le dossier décompressé. Les cinq notebooks ont été validés sur un environnement Python local, à l'exception des cellules nécessitant des checkpoints non disponibles. Les versions exactes de l'environnement de validation se trouvent dans `versions_validation.txt`.

```bash
python -m venv .venv
# Linux / macOS : source .venv/bin/activate
# Windows PowerShell : .venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt
python -m spacy download fr_core_news_sm
# TP 5 : dépendances et checkpoints préentraînés
python -m pip install -r requirements_transformers.txt
python preload_models.py
python -m jupyter lab
```

Si la machine dispose d'un GPU, installez la version PyTorch adaptée au matériel à partir de https://pytorch.org/get-started/locally/ . Le code TP05 sélectionne CPU ou CUDA automatiquement. Les checkpoints publics nécessitent une connexion lors du premier usage ; prévoyez du stockage et du temps de téléchargement. Le modèle spaCy est requis pour la partie lemmatisation du TP1. Il n'est pas nécessaire pour les autres expériences. En cas d'absence de réseau, le pack permet de travailler sur les quatre premiers TP, à l'exception de la lemmatisation spaCy, et sur les parties numériques/lexicales du TP5 avec PyTorch installé. Aucun résultat de modèle manquant n'est simulé.

Ouvrir `notebooks_etudiants/TP01_etudiant.ipynb`, puis TP02 à TP05. Le notebook cherche automatiquement la racine du dossier, où doit se trouver `common.py`. Compléter les TODO ; les cellules sont volontairement incomplètes. Les exercices de code sont numérotés comme dans les PDF. Pour les notebooks corrigés du formateur, ouvrir `corriges/` puis Kernel > Restart & Run All ; dans TP05, mettre `RUN_PRETRAINED=True` après téléchargement des modèles. Les sorties sauvegardées dans les corrigés proviennent des exécutions locales ; les durées sont indicatives, la reproductibilité exacte peut dépendre de la version des bibliothèques et du hash Python (notamment Gensim). Pour limiter la variabilité, fixer `PYTHONHASHSEED=42` avant de lancer Jupyter, conserver les versions des bibliothèques et workers=1.

## Données incluses — aucun téléchargement requis pour ce corpus

| Fichier | Lignes | Contenu |
|---|---:|---|
| `data/tickets.csv` | 11 520 | Tickets français synthétiques, huit intentions, 96 familles de formulation, partitions fixées |
| `data/tickets_audit.csv` | 7 890 | Copie du train avec 160 duplications injectées, 12 contradictions de label, 30 textes manquants et 8 labels manquants. Des collisions d'audit normalisées peuvent également apparaître. |
| `data/similarite_triplets.csv` | 24 | Ancre, paraphrase positive et négatif difficile. Diagnostic qualitatif volontairement exigeant, pas benchmark représentatif. |

Le corpus principal est généré par `generate_corpus.py` (seed 42) à partir de 12 gabarits différents par intention, combinés avec des valeurs variables et des artefacts techniques. Train = 7 680 (64 familles), validation = 1 920 (16 familles), test = 1 920 (16 familles). Les familles de formulation sont disjointes entre partitions : on mesure une généralisation à des formulations nouvelles, et non la reconnaissance d'un même gabarit répété. Les 11 520 textes ne sont pas 11 520 demandes de vrais clients : corpus pédagogique fictif, volontairement répétitif, résultats non généralisables à une population réelle. Les références et les villes sont générées aléatoirement. Ne jamais utiliser `id`, `family`, `split` ou `label` comme feature textuelle. Le fichier d'audit est une copie altérée du train, pas une source supplémentaire d'entraînement. Les labels de test sont présents pour une éventuelle vérification finale ; ne pas s'en servir pour sélectionner les méthodes.

## Extension : jeu public MASSIVE (français)

MASSIVE fr-FR est un corpus d'intentions de commandes d'assistant vocal, distinct des tickets de transport. Les données originales sont sous CC BY 4.0, Copyright Amazon.com Inc. ou ses affiliés. Attribution : FitzGerald et al., *MASSIVE: A 1M-Example Multilingual Natural Language Understanding Dataset*, https://github.com/alexa/massive ; fiche https://huggingface.co/datasets/AmazonScience/massive ; licence https://github.com/alexa/massive/blob/main/NOTICE.md . D'après la fiche, le split fr-FR contient 11 514 train, 2 033 validation et 2 974 test (16 521 au total).

```bash
python -m pip install datasets
python download_massive.py
```

Ce script télécharge et convertit le corpus en `data/massive_fr.csv` lorsque l'environnement a accès à Internet. Il n'a pas été exécuté ici, faute d'accès réseau. Les notebooks principaux utilisent uniquement les fichiers synthétiques fournis ; pour MASSIVE, adapter le chargement, les exemples et les éventuels contrôles de doublons/labels. Le jeu public peut servir d'extension ou de point de départ pour un projet distinct, mais aucun test caché de projet noté n'est fourni dans ce pack.

## Sources et PDF LaTeX (pack formateur)

Les cinq livrets sont compilés avec XeLaTeX. Les fichiers `latex/TP01.tex` à `TP05.tex` et `latex/style.tex` permettent de les modifier. Le guide formateur est également écrit en LaTeX. Les sources nécessitent TeX Live avec XeLaTeX, babel français, tcolorbox, TikZ, fontspec et les polices Lato et DejaVu Sans Mono installées sur la machine. À la racine :

```bash
cd latex
xelatex -interaction=nonstopmode -halt-on-error -output-directory=../pdf TP01.tex
# répéter pour TP02, TP03, TP04, TP05 et Guide_formateur
```

Le guide donne les numéros exacts de slides de la V3 *EPITA_NLP_V3_From_Text_to_Decision* (102 slides), une proposition de déroulement sur deux journées, les extensions et les résultats des corrections. Le parcours complet dépasse 3h30 ; utiliser le parcours condensé du guide pour préserver du temps de projet. Le format est pédagogique : les scores faibles ne sont pas des erreurs à masquer, mais des occasions d'analyser un changement de formulation.
