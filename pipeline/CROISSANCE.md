# Croissance @worldcut_daily (autopilote, validé par Yohann le 16/12/2026)

Objectif : gagner des abonnés. **Depuis le 21/12/2026, la charte est la formule « l'actu en 20 secondes » de CONSIGNES.md** (Flash d'une info, 15-25 s, Focus 30-40 s, DA rouge/noir, fond « ambiance TV », pas d'image sur les sujets sensibles, voix vérifiée, aucune info inventée), décidée par Claude sur carte blanche de Yohann. Ce fichier règle **l'emballage et la diffusion** : accroches, titres, légendes, hashtags, horaires, réseau par vidéo, stories. Il s'applique à **tous les runs** (Flash, Focus, veille) en complément de CONSIGNES.md et PUBLICATION.md.

**Interdits absolus** : aucun like, follow, commentaire ou message automatisé depuis le compte (Instagram a déjà restreint l'activité le 8/12, TikTok bloque la navigation automatisée). Pour les réponses aux commentaires et les messages de collaboration : préparer des textes pour Yohann, qu'il envoie lui-même. Jamais le connecteur Buffer de Claude (autre compte) : seulement `pipeline/buffer_wcd.py`.

## 1. Ce que disent les chiffres
- **Diagnostic du 21/12/2026 (refonte)** : durée moyenne de visionnage 4 à 7 s sur TikTok et Instagram, quelle que soit la longueur ; TikTok bloqué à ~250 vues par vidéo (le groupe de test) ; les 3 premières secondes du Journal étaient fixes, puis le sommaire ; ~6 s de fin sans info. Les vidéos à une info faisaient ~1 000 vues sur YouTube (9-11/12) contre 22 à 249 pour le Journal. D'où la formule 20 s (CONSIGNES.md). **Indicateur n° 1 à suivre chaque semaine : `averageTimeWatched` divisé par la durée de la vidéo** (objectif > 50 %), puis vues TikTok au-dessus de 300.

### Bilan du 27/12/2026 (1re semaine de la formule 20 s, `bilans/2026-12-27.md`)
- **Abonnés** : YouTube 25 (21 au 20/12), TikTok 26 au 25/12 (18 au 20/12), Instagram 16 au 26/12 (11 au 20/12).
- **Vues médianes par vidéo, 13-19/12 → nouvelle formule (21/12 19h au 26/12)** : TikTok 243 → 817, YouTube 212 → 1 128, Instagram 112 → 137. **Attention** : sur TikTok, le plafond des 250 vues avait déjà sauté les 20 et 21/12 avec l'ancienne formule (4 vidéos, médiane 757). La hausse TikTok ne prouve donc pas que la formule en est la cause. Sur YouTube, le Flash de 18h30 fait 784 à 1 817 vues à chaque fois (l'ancienne formule allait de 16 à 1 080).
- **Durée regardée / durée de la vidéo** : TikTok 13 % → 28 %, Instagram 14 % → 31 %. L'objectif de 50 % est loin, et le gain vient des vidéos plus courtes : on regarde toujours 6 s en moyenne (7,9 s avant sur TikTok, 8,1 s sur Instagram). **Le problème à régler reste les secondes 3 à 8.**
- **Un seul vrai carton** : Buzz Teddy Riner, 10 297 vues TikTok (10,8 s regardées). Les 3 autres Buzz font 738 à 880, comme un Flash : c'est le sujet (star + polémique du jour) qui a porté, pas le format.
- **Ce qui retient le plus** (secondes regardées sur TikTok) : Teddy Riner 10,8, Intermarché/Danone 9,9, résultat Doumbè - Jake Paul 8,3. Point commun : **un nom que tout le monde connaît dès le hook**. Ce qui retient le moins : « Peux-tu rendre ton cadeau de Noël ? » 2,7 (hook en question, sans fait nouveau), Pneus neige 3,9.
- **Voix de fin, question contre « Abonne-toi »** (TikTok, 11 contre 7 vidéos) : 8 commentaires contre 9, dont 4 sur la mort de Clint Eastwood ; durée regardée 28 % contre 23 %. Pas de différence nette sur Instagram (30 % contre 30 %, 0 commentaire). **Expérience non concluante.**
- **Horaires** : 7h45 est le meilleur sur Instagram (médiane 206, contre 137 tous créneaux confondus), 12h30 le plus faible sur Instagram (104) et TikTok (772). Une seule semaine, 4 à 5 vidéos par créneau : à confirmer le 3/1.

### Bilan du 20/12/2026 (ancienne formule, `bilans/2026-12-20.md` ; bilan initial : `bilans/2026-12-16.md`)
- **Abonnés** : YouTube 21 (19 au 13/12), TikTok 18 au 17/12 (13 au 13/12), Instagram 12 (5 au 13/12). Au 15/12 : YouTube 19, TikTok 13, Instagram 6. Cette semaine, Instagram et TikTok gagnent plus que YouTube.
- **YouTube : le Focus gagne nettement** (semaine du 13 au 19/12) : Focus 680 vues en moyenne, L'hebdo 210, Journal 54. Expérience « YouTube au Focus » confirmée. Meilleur post de la semaine : Focus Le Pen fixée sur son sort avant le 1er tour (1 071 vues YouTube, 7 commentaires). Bilan initial : vidéos à une info 720 vues contre 435 pour le Journal.
- **TikTok stable** : 244 vues en moyenne (279 au bilan initial) ; Focus 258, Journal 239, L'hebdo 229. Les Focus font presque tous les commentaires (15 sur 17).
- **Instagram : les reels progressent** depuis le Journal à 60 s : Journal 117 vues (84 au bilan initial), Focus 104 (80), L'hebdo 113. Cette semaine le matin (87) fait mieux que le soir (46), l'inverse du bilan initial : pas de conclusion, on garde le planning.
- **Ce qui marche : l'info pratique et les décisions qui touchent la vie des gens** (grève Air France à Noël, places à la fac, Le Pen et la présidentielle, budget et censure, tsunami de cocaïne : 371 vues Instagram). Ce qui marche moins : climat/science, sujets sans conséquence directe.
- **Carrousels Instagram** : 2 vues en moyenne puis 0 ; **supprimés le 18/12/2026 par Yohann** (« ça fait 0 vues ») : sur Instagram on ne publie plus que la vidéo (reel) et la story. Ne pas les reproposer.
- **Stories** : Buffer ne remonte pas leurs vues (≈ 2 vues affichées, posts sans légende classés « flash/alerte » par bilan.py). Les juger dans l'appli Instagram, pas dans le bilan.

## 2. Réglages appliqués (mis à jour chaque semaine par le bilan du dimanche)
<!-- REGLAGES:DEBUT : seule partie que la tâche hebdo modifie toute seule -->
- **Semaine du 28/12/2026 au 3/1/2027** : planning et réseaux inchangés (Flash 7h45, Focus/Flash 12h30 lun-ven, Flash 11h sam-dim, Flash 18h30 seule vidéo YouTube, Flash 21h).
- **Expérience de la semaine : le début du hook.** Alterner deux types et le noter dans le JSON :
  - `"experience": "nom"` : le hook commence par (ou contient dans ses 3 premiers mots) un nom que tout le monde connaît, personne ou marque (« Intermarché stoppe des produits Danone », « Doumbè met Jake Paul KO ») ;
  - `"experience": "toi"` : le hook commence par la conséquence pour la personne (« Ton Livret A pourrait passer à 2,5 % »).
  - Viser autant de l'un que de l'autre, en gardant le hook qui va naturellement avec l'info (jamais un nom plaqué pour attirer). Sujet sensible : pas d'expérience, champ absent. Le 3/1, comparer la durée regardée / durée de la vidéo (médiane TikTok et Instagram).
- **`voix_fin`** : l'expérience « question / abonne » est terminée, sans gagnant. Continuer d'alterner, avec environ 2 questions pour 1 « Abonne-toi ». Sujet sensible : « Abonne-toi », jamais de question. Ne plus utiliser `"experience"` pour ça.
- **Hook : un fait, pas une question** (« Peux-tu rendre ton cadeau de Noël ? » : 2,7 s regardées, le pire score de la semaine).
- **2e phrase = le détail le plus fort** (chiffre, nom, rebondissement), pas le contexte : les gens partent vers la 6e seconde. Le contexte vient en 3e.
- **Flash de 18h30 (YouTube)** : à force égale, prendre une info conso, argent ou vie quotidienne avec une marque ou un nom connu (Intermarché 1 817 vues, présidentielle avancée 1 237).
- **Buzz** : à clips équivalents, préférer celui qui montre une personnalité connue dans une situation inattendue et discutée. Si l'authenticité est contestée, le dire dans la vidéo.
- **Sujets de la semaine** : « ce qui change au 1er janvier 2027 », **une info par vidéo** du 29/12 au 1/1, jamais une liste fourre-tout. Pistes à revérifier dans 2 médias reconnus le jour même : tarifs des timbres, retraites, DPE des logements chauffés à l'électricité, cumul emploi-retraite. Le Smic a déjà augmenté au 1er décembre selon la presse : ne pas l'annoncer comme une nouveauté du 1er janvier. Budget 2027 : ne donner que ce qui est voté.
<!-- REGLAGES:FIN -->

## 3. Accroches (hook, accroche_dite, écran d'accroche)
- **Le hook se lit en moins de 2 secondes** (≤ 40 caractères, 4 à 8 mots) et la 1re phrase dite donne le fait tout de suite : pas de « Voici », pas de date, pas de nom d'émission.
- **L'info qui touche le plus de monde en premier**, dite avec sa conséquence concrète : « Grève Air France du 17 au 26 décembre : vos vols de Noël menacés » plutôt que « Air France : préavis de grève ».
- Formules qui marchent en actu courte : chiffre fort en tête (« 7 tonnes de cocaïne… »), « ce qui change pour vous », date ou échéance (« dès mardi », « au 1er janvier »), nom connu + verbe d'action. Toujours strictement factuel, jamais de faux suspense ni de question piège.
- Mettre dans le hook le nom connu de l'info (marque, star, appli) quand il y en a un : c'est ce qui a le mieux retenu la semaine du 21/12.
- Sujet sensible (décès, attentat, catastrophe) : accroche sobre, sans effet.
- Entre deux infos de même force, préférer pour le hook celle qui a une conséquence pratique (prix, transports, argent, école, santé).

## 4. Titres, légendes et hashtags (recherche YouTube et TikTok)
Les gens tapent des mots-clés : le titre et la 1re ligne doivent contenir **les mots exacts qu'on chercherait** (nom propre, objet, année).
- **Titre YouTube et TikTok (= hook passé à buffer_wcd.py)** : mot-clé principal au début, ≤ 70 caractères, avec l'année ou la date si la recherche s'y prête (« Prime de Noël 2026 : versée dès mardi »). Pas d'emoji dans le hook.
- **1re ligne de la légende** = le hook ; **2e ligne** = une phrase de recherche avec la date en toutes lettres, ex. « Le paiement en ligne des amendes est suspendu depuis jeudi 24 décembre 2026. ».
- Puis les sources (CONSIGNES.md, étape 6), et **une question simple pour faire réagir** en fin de légende, sur le sujet du hook (« Vous partez en vacances pendant la grève ? »). Jamais de question sur un sujet sensible.
- **Hashtags : 4 à 5**, en fin de légende : `#actu` + `#infos` + 2 ou 3 hashtags du sujet du hook (nom propre ou mot recherché : `#airfrance`, `#greve`, `#budget2027`). Pas de hashtags génériques à rallonge (`#fyp`, `#viral`).
- TikTok lit le texte de la légende pour la recherche : les mots-clés doivent y être écrits en clair, pas seulement en hashtag.

## 5. ~~Story Instagram~~ (ARRÊTÉE le 21/12/2026 : 12 abonnés, elle ne touche personne et prend une place dans les 10 posts programmés)
Après chaque Journal (8h30 et 18h) et chaque Focus :
1. `python3 -I pipeline/story.py <dossier>/journal.json <dossier>/story.png` (ou `focus.json`), regarder l'image, la pousser sur main avec le reste.
2. `python3 -I pipeline/buffer_wcd.py story <dossier> <heure de la vidéo + 5 min>` (Journal 8h30 : après le « ok » de Yohann, comme la vidéo ; `--essai` avant).
- La story reprend le hook et les rubriques du jour et renvoie vers la vidéo du profil. Option **« Le saviez-vous ? »** : ajouter au JSON `"saviez_vous": {"texte": "<fait chiffré tiré d'un article source, ≤ 120 caractères>", "source": "<média>"}` ; à utiliser au plus une fois par jour, sur le Focus de préférence.
- Une story compte dans les 10 posts programmés du plan gratuit : si la limite est atteinte, sauter la story (jamais la vidéo).
- Sondages et quiz : les stickers interactifs ne passent pas par l'API. Les proposer à Yohann dans le résumé hebdo s'il veut en poser à la main.

## 6. Ce que Yohann fait à la main (proposé, jamais automatisé)
- **Épingler 3 publications** sur Instagram et TikTok : les 3 vidéos les plus vues. Le bilan hebdo dit lesquelles.
- Répondre aux commentaires : le bilan hebdo prépare des réponses courtes s'il y a des commentaires.

## 7. Veille des tendances (à chaque bilan hebdo)
- Regarder ce qui marche cette semaine dans l'actu courte en français (HugoDécrypte, Brut, franceinfo, Le Monde, Konbini sur TikTok/Reels/Shorts) : formats, accroches, sujets qui font des vues. S'en inspirer pour l'emballage, jamais copier un texte ni une image.
- Repérer les sujets de saison très recherchés et les placer en Focus quand une actu les porte. **Fin décembre : « ce qui change au 1er janvier 2027 » (prix, salaires, impôts, transports)**, bilans de l'année, fêtes (grèves, météo, trafic). Début janvier : soldes, galette, bonnes résolutions chiffrées.
- Pratiques de référence des médias jeunes (sources du 16/12/2026 : Metricool, comparatif Shorts/Reels/TikTok ; dossiers VL Média et The Media Leader sur HugoDécrypte) : sous-titres à l'écran, première seconde lisible sans le son, une info = une vidéo, ton clair et neutre, série récurrente à heure fixe.

- **Relevé du 27/12/2026 (Google Trends France, 7 jours)** : Noël, Clint Eastwood, la série Harry Potter, Isabelle Adjani, Agirc-Arrco, foot anglais, Top 14. Les gens cherchent surtout des **noms propres** (stars, séries, clubs) : une raison de plus de mettre le nom dans le hook et le titre.
- **Présidentielle 2027 et pluralisme** (CB News/AFP, 19/11/2026) : l'Arcom demandera un accès équitable des candidats du 16/3 au 4/4, puis une stricte égalité du 5 au 30/4, aux « gros créateurs » vidéo. Le compte est petit et l'article ne donne pas de seuil, mais mieux vaut varier les candidats traités.

## 8. Le bilan hebdo (tâche du dimanche 20h17, nouveau fil à chaque run)
1. `python3 -I pipeline/bilan.py 7 > bilans/<AAAA-MM-JJ>.md` (statistiques Buffer des 7 derniers jours) ; ajouter en tête les abonnés par réseau si le connecteur Metricool est disponible (lecture seule : IGEV01, TKEV07, YTEV01, brandId 8562142 ; ne jamais publier avec Metricool).
2. Comparer avec le bilan précédent : réseau, format, créneau, top/flop, expérience en cours.
3. **Appliquer seul** les ajustements d'emballage et de diffusion, uniquement dans la partie « Réglages appliqués » (§ 2) et, si besoin, §§ 3 à 7 de ce fichier : accroches, titres, légendes, hashtags, réseau d'une vidéo, story, une nouvelle expérience par semaine au plus. Pousser sur main (commit « Bilan hebdo du <date> »).
4. **Ne jamais changer seul** la charte ni CONSIGNES.md (formule 20 s, durées, DA, musique, voix, rythme de publication) : si les chiffres montrent un vrai problème, le proposer à Yohann dans le résumé.
5. Résumé court pour Yohann : abonnés (évolution), 3 chiffres clés, ce qui a changé, l'expérience de la semaine, posts à épingler, réponses aux commentaires préparées, propositions éventuelles.
