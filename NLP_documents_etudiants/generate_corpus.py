from pathlib import Path
import random, re, unicodedata, html, csv
import pandas as pd
ROOT=Path(__file__).resolve().parent; D=ROOT/'data'; D.mkdir(exist_ok=True)
r=random.Random(42)
# Each string is a distinct template family; train/validation/test deliberately separate.
T={
'annulation_client':[
'Je souhaite annuler ma réservation pour {route} le {day}', 'Pouvez-vous supprimer mon billet pour {route} prévu {day}', 'Je ne pourrai pas voyager {day}, merci de résilier la réservation {ref}', 'Je voudrais renoncer à mon voyage vers {dest} et savoir comment procéder', 'Merci de clôturer mon dossier {ref}, je ne pars plus à {dest}', 'Je dois décommander mon trajet {route}, prévu pour {day}', 'Je veux abandonner ce déplacement vers {dest}, quelles démarches dois-je suivre', 'Le voyage {route} ne m’intéresse plus, est-il possible de supprimer le billet',
'Je change de projet et ne prendrai finalement pas le vol {ref}', 'Nous ne partons plus vers {dest}, retirez-nous du voyage du {day}',
'Je vous demande de mettre fin à mon contrat de transport {ref} avant le départ', 'Je ne souhaite plus utiliser mon titre de voyage vers {dest}, merci de le retirer'],
'incident_vol':[
'Mon vol {ref} vers {dest} a été annulé par la compagnie le {day}', 'Le départ pour {route} a été reporté de {hours} heures', 'Le vol {ref} est bloqué au sol depuis {hours} heures', 'Vous avez supprimé mon trajet {route}, quelle solution de remplacement proposez-vous', 'Nous sommes coincés à {dest} suite à un problème technique', 'La compagnie a modifié mon horaire du {day} sans me demander', 'On m’a refusé l’embarquement sur {ref} alors que j’avais un billet valide', 'Le retard du départ vers {dest} me fait rater ma correspondance',
'Votre équipage annonce que nous ne décollerons pas pour {dest}', 'Le tableau affiche départ supprimé pour {ref}, je suis à l’aéroport',
'Notre avion prévu {day} n’est jamais arrivé, pouvez-vous nous réacheminer', 'Je suis immobilisé en transit vers {dest} à cause de votre transporteur'],
'modification':[
'Je voudrais modifier mon billet {ref} pour partir {day}', 'Puis-je déplacer ma réservation {route} à une autre date', 'Je veux changer la destination de mon voyage pour {dest}', 'Une erreur s’est glissée dans le nom du passager sur {ref}', 'Est-ce possible de décaler mon départ du {day} de {hours} heures', 'J’aimerais échanger mon billet {route} contre un départ ultérieur', 'Je souhaite ajouter un passager au dossier {ref}', 'Pouvez-vous rectifier mon itinéraire vers {dest} sans annuler le voyage',
'Je veux conserver le trajet mais voyager un autre jour que {day}', 'Merci de corriger les coordonnées du voyageur pour le dossier {ref}',
'Mon emploi du temps a changé, je dois reprogrammer le déplacement vers {dest}', 'Comment actualiser mon titre de transport {ref} pour une nouvelle escale'],
'remboursement':[
'Je n’ai toujours pas reçu le remboursement du billet {ref} de {amount} euros', 'Je demande le retour de la somme versée pour {route}', 'Quand allez-vous me restituer les {amount} euros payés le {day}', 'Le crédit promis suite à l’annulation de {ref} n’apparaît pas', 'Mon dossier de remboursement {ref} reste en attente', 'Puis-je récupérer l’argent de mon voyage vers {dest}', 'Le montant rendu sur mon compte est inférieur à {amount} euros', 'Vous avez accepté ma demande mais aucun virement pour {ref}',
'Le prix du billet doit m’être reversé suite au problème du {day}', 'J’attends depuis {day} que les fonds reviennent sur ma carte',
'Je souhaite connaître le délai de restitution de la somme engagée sur {ref}', 'Le dédommagement promis pour {route} n’a jamais été crédité'],
'paiement':[
'Mon paiement de {amount} euros pour {ref} a échoué', 'La carte bancaire est refusée quand je valide le billet vers {dest}', 'Vous m’avez débité deux fois {amount} euros pour le même dossier', 'Je ne parviens pas à finaliser le règlement de {ref}', 'La transaction du {day} est bloquée sur la page de paiement', 'Quel moyen de paiement acceptez-vous pour {route}', 'Le code de validation bancaire ne fonctionne pas pour {ref}', 'Le prix affiché et le montant débité de {amount} euros ne correspondent pas',
'Au moment de payer le voyage vers {dest}, la page se fige', 'Je vois deux prélèvements pour une seule réservation {ref}',
'Impossible de régler la commande {ref} avec mon moyen habituel', 'L’autorisation bancaire est rejetée pour la somme de {amount} euros'],
'bagage':[
'Ma valise n’est pas arrivée à {dest} sur le vol {ref}', 'Puis-je ajouter un bagage en soute pour le trajet {route}', 'Quel poids de valise est autorisé le {day}', 'Ma valise a été endommagée pendant le trajet vers {dest}', 'J’ai oublié mon sac dans l’avion {ref}', 'Je cherche mon bagage depuis mon arrivée à {dest}', 'Combien coûte une valise supplémentaire pour {route}', 'Le tapis roulant ne délivre pas mon sac du vol {ref}',
'Je ne retrouve pas mes effets personnels après le voyage vers {dest}', 'Est-ce que les dimensions de mon sac cabine sont acceptées pour {ref}',
'Mes affaires transportées en soute sont introuvables depuis {day}', 'Je dois enregistrer un second sac pour ma liaison {route}'],
'compte':[
'Je ne peux plus me connecter à mon espace client depuis {day}', 'J’ai oublié mon mot de passe, mon dossier est {ref}', 'Le lien de réinitialisation expire après quelques minutes', 'Mon identifiant est refusé sur le site depuis {day}', 'Le code de connexion ne m’arrive pas sur mon téléphone', 'Je voudrais modifier l’adresse de mon profil client {ref}', 'L’application se ferme quand je tente d’ouvrir mon compte', 'Mon profil est verrouillé et je ne peux pas consulter {ref}',
'Je suis déconnecté à chaque ouverture de mon espace personnel depuis {day}', 'Comment récupérer les accès à mon profil associé au dossier {ref}',
'La procédure d’authentification de mon compte ne se termine jamais', 'Je n’arrive plus à entrer dans la zone réservée aux utilisateurs pour consulter {ref}'],
'facture':[
'Pouvez-vous envoyer la facture du billet {ref} de {amount} euros', 'J’ai besoin d’un justificatif comptable pour le trajet {route}', 'La facture du {day} contient une erreur de nom', 'Merci de me transmettre un document avec TVA pour {ref}', 'Je ne retrouve pas le reçu de mon achat vers {dest}', 'Mon employeur demande une pièce comptable pour les {amount} euros', 'Comment télécharger le justificatif de réservation {ref}', 'La facture doit être au nom de mon entreprise pour le voyage {route}',
'Je dois prouver cette dépense professionnelle effectuée {day}', 'Pouvez-vous rééditer le document fiscal correspondant au billet {ref}',
'Il manque la pièce justificative pour déclarer les frais de déplacement vers {dest}', 'Je cherche une attestation du montant acquitté pour mon dossier {ref}']}
origins=['Paris','Lyon','Bordeaux','Nantes','Lille','Nice','Marseille','Toulouse','Strasbourg','Rennes']
dests=['Madrid','Rome','Lisbonne','Berlin','Casablanca','Tunis','Athènes','Londres','Montréal','Oslo','Dublin','Prague','Venise','Bruxelles','Genève','Porto','Séville','Copenhague','Vienne','Istanbul']
days=['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche','demain','la semaine prochaine','le 12 janvier','le 28 février','le 3 mars']
prefix=['','Bonjour, ','Bonsoir, ','Bonjour à tous, ','Bonjour le service client, ','S’il vous plaît, ','Petite question : ','URGENT : ','Madame, Monsieur, ']
suffix=['',' Merci.',' Merci de votre aide.',' Pouvez-vous me répondre ?',' Cordialement.',' Que dois-je faire ?',' J’attends votre retour.',' Je suis un peu perdu.',' Merci d’avance !',' Bonne journée.']
# Assign disjoint template families before text generation, not after. A unique neutral ref suffix avoids duplicates without encoding the label.
rows=[]; seen=set(); k=0
for label,forms in T.items():
 for i,tmpl in enumerate(forms):
  split='train' if i<8 else 'validation' if i<10 else 'test'
  for j in range(120):
   k+=1; ref=f'DS{r.randrange(100000,999999)}'; dest=r.choice(dests)
   route=f'{r.choice(origins)}–{dest}'
   base=tmpl.format(route=route,dest=dest,day=r.choice(days),ref=ref,hours=r.randrange(1,13),amount=r.randrange(40,850))
   raw=r.choice(prefix)+base+r.choice(suffix)
   if ref not in raw: raw+=f' (réf. {ref})'
   # independently inject technical artifacts, lexical variation and sentiment markers
   if r.random()<.13: raw='<p>'+html.escape(raw).replace(' ','&nbsp;',2)+'</p>'
   if r.random()<.10: raw=raw.upper()
   if r.random()<.13: raw=raw.replace(' ','   ',2)
   if r.random()<.08: raw=raw+' !!!'
   if r.random()<.07: raw=raw.replace('remboursement','remboursemment').replace('réservation','reservasion').replace('paiement','payement').replace('bagage','bagge')
   if r.random()<.06: raw+=r.choice([' 😡',' 😕',' 🙂'])
   if r.random()<.08: raw=unicodedata.normalize('NFD',raw)
   if raw in seen: raw+=f' [message {k}]'
   seen.add(raw)
   rows.append({'id':f'T{k:05d}','text':raw,'label':label,'split':split,'family':f'{label}_{i:02d}'})
df=pd.DataFrame(rows).sample(frac=1,random_state=42).reset_index(drop=True)
df.to_csv(D/'tickets.csv',index=False)
audit=df[df.split=='train'].copy()
audit=pd.concat([audit,audit.sample(160,random_state=6).assign(id=lambda d:'D-'+d.id),audit.sample(12,random_state=7).assign(id=lambda d:'C-'+d.id,label=lambda d:d.label.map(lambda v:next(x for x in T if x!=v))),audit.sample(30,random_state=8).assign(id=lambda d:'M-'+d.id,text=''),audit.sample(8,random_state=9).assign(id=lambda d:'L-'+d.id,label='')],ignore_index=True).sample(frac=1,random_state=8)
audit.to_csv(D/'tickets_audit.csv',index=False)
triples=[
('Je souhaite annuler mon vol','Je ne voyagerai finalement pas, supprimez mon billet','Mon vol a été annulé par la compagnie'),
('Je voudrais supprimer ma réservation','Je renonce à ce déplacement et ne partirai plus','Je voudrais modifier ma réservation'),
('Merci de décommander mon billet','Je souhaite renoncer au trajet prévu','Merci de me faire parvenir le reçu du billet'),
('Le départ a été repoussé de trois heures','Notre avion décolle beaucoup plus tard que prévu','Je souhaite repousser mon départ de trois heures'),
('La compagnie a supprimé mon vol','Le transporteur ne réalise plus la liaison prévue','Je veux supprimer mon vol'),
('J’ai raté ma correspondance à cause du retard','Le premier trajet est arrivé trop tard pour le second','Je veux changer de correspondance'),
('Je veux changer la date du billet','Puis-je voyager un autre jour avec ma réservation','Je veux annuler le billet'),
('Le nom sur mon billet est incorrect','Il faut rectifier l’identité du passager','Le nom sur ma facture est incorrect'),
('Je souhaite ajouter un passager','Puis-je faire voyager une personne de plus','Je souhaite ajouter une valise'),
('Je n’ai pas reçu le remboursement','L’argent promis n’est pas revenu sur mon compte','Je n’ai pas reçu le code de connexion'),
('Quand vais-je récupérer les sommes versées','Quel est le délai de restitution du montant payé','Quand vais-je devoir payer la réservation'),
('La somme rendue est incomplète','Vous ne m’avez reversé qu’une partie du prix','Vous avez prélevé une somme en double'),
('Ma carte est refusée','Je ne parviens pas à régler avec mon moyen bancaire','Ma valise est refusée en cabine'),
('On m’a débité deux fois','Deux prélèvements apparaissent pour un achat','On m’a remboursé deux fois'),
('La transaction est bloquée','La validation du règlement ne se termine pas','Le compte est bloqué'),
('Ma valise est perdue','Mes affaires n’ont pas été livrées après le vol','Mon billet est perdu'),
('Quel est le poids maximal du sac cabine','Combien de kilos puis-je transporter à bord','Quel est le prix maximal du billet'),
('Mon bagage est cassé','Ma valise est arrivée abîmée','Mon vol est annulé'),
('J’ai oublié mon mot de passe','Je ne me souviens plus de mes identifiants','J’ai oublié mon bagage'),
('Je ne peux pas ouvrir mon espace personnel','Impossible de me connecter à mon profil','Je ne peux pas régler mon billet'),
('Mon code d’authentification ne fonctionne pas','La vérification de mon identité échoue à la connexion','Mon code bancaire est refusé au paiement'),
('Je voudrais une facture','Merci de transmettre le justificatif comptable','Je voudrais un remboursement'),
('La facture doit mentionner ma société','Le reçu doit être réédité au nom de mon employeur','Le billet doit mentionner mon nom'),
('Où télécharger mon reçu','Comment récupérer la preuve de mon achat','Où télécharger ma carte d’embarquement')]
pd.DataFrame(triples,columns=['anchor','positive','negative']).assign(id=lambda d:['P%02d'%i for i in range(1,len(d)+1)]).to_csv(D/'similarite_triplets.csv',index=False)
print(df.groupby(['split','label']).size().unstack().to_string());print('audit',len(audit),'triplets',len(triples),'unique',df.text.nunique())
