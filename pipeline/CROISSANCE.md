> **LUNDI 21/12/2026 SEULEMENT (Yohann, 20/12)** : L'hebdo du 20/12 a été renvoyé sur YouTube à 14h44 (refusé à 10h, limite Buffer). Buffer semble compter 1 Short par 24 h glissantes, donc **ce lundi le Focus de 12h30 part avec `--sans-youtube`** et c'est le **Journal de 18h qui part sur YouTube** (sans `--sans-youtube`). Le Journal de 8h30 reste sans YouTube. Instagram et TikTok inchangés. Dès le mardi 22/12, règle normale (YouTube = Focus 12h30).

# Croissance @worldcut_daily (autopilote, validé par Yohann le 16/12/2026)

Objectif : gagner des abonnés sans toucher à la charte (6 rubriques dans l'ordre, DA rouge/noir, sommaire, outro, fond « ambiance TV », pas d'image sur les sujets sensibles, voix vérifiée, aucune info inventée). Ce fichier règle **l'emballage et la diffusion** : accroches, titres, légendes, hashtags, horaires, réseau par vidéo, stories. Il s'applique à **tous les runs** (Journal, Focus, L'hebdo, veille) en complément de CONSIGNES.md et PUBLICATION.md.

**Interdits absolus** : aucun like, follow, commentaire ou message automatisé depuis le compte (Instagram a déjà restreint l'activité le 8/12, TikTok bloque la navigation automatisée). Pour les réponses aux commentaires et les messages de collaboration : préparer des textes pour Yohann, qu'il envoie lui-même. Jamais le connecteur Buffer de Claude (autre compte) : seulement `pipeline/buffer_wcd.py`.

## 1. Ce que disent les chiffres (bilan du 20/12/2026, `bilans/2026-12-20.md` ; bilan initial : `bilans/2026-12-16.md`)
- **Abonnés** : YouTube 21 (19 au 13/12), TikTok 18 au 17/12 (13 au 13/12), Instagram 12 (5 au 13/12). Au 15/12 : YouTube 19, TikTok 13, Instagram 6. Cette semaine, Instagram et TikTok gagnent plus que YouTube.
- **YouTube : le Focus gagne nettement** (semaine du 13 au 19/12) : Focus 680 vues en moyenne, L'hebdo 210, Journal 54. Expérience « YouTube au Focus » confirmée. Meilleur post de la semaine : Focus Le Pen fixée sur son sort avant le 1er tour (1 071 vues YouTube, 7 commentaires). Bilan initial : vidéos à une info 720 vues contre 435 pour le Journal.
- **TikTok stable** : 244 vues en moyenne (279 au bilan initial) ; Focus 258, Journal 239, L'hebdo 229. Les Focus font presque tous les commentaires (15 sur 17).
- **Instagram : les reels progressent** depuis le Journal à 60 s : Journal 117 vues (84 au bilan initial), Focus 104 (80), L'hebdo 113. Cette semaine le matin (87) fait mieux que le soir (46), l'inverse du bilan initial : pas de conclusion, on garde le planning.
- **Ce qui marche : l'info pratique et les décisions qui touchent la vie des gens** (grève Air France à Noël, places à la fac, Le Pen et la présidentielle, budget et censure, tsunami de cocaïne : 371 vues Instagram). Ce qui marche moins : climat/science, sujets sans conséquence directe.
- **Carrousels Instagram** : 2 vues en moyenne puis 0 ; **supprimés le 18/12/2026 par Yohann** (« ça fait 0 vues ») : sur Instagram on ne publie plus que la vidéo (reel) et la story. Ne pas les reproposer.
- **Stories** : Buffer ne remonte pas leurs vues (≈ 2 vues affichées, posts sans légende classés « flash/alerte » par bilan.py). Les juger dans l'appli Instagram, pas dans le bilan.

## 2. Réglages appliqués (mis à jour chaque semaine par le bilan du dimanche)
<!-- REGLAGES:DEBUT : seule partie que la tâche hebdo modifie toute seule -->
- **Semaine du 21 au 27/12/2026** (bilan du 20/12)
- **YouTube reste au Focus de 12h30 en semaine** (680 vues contre 54 pour le Journal la semaine passée). Le Journal de 8h30 et celui de 18h partent avec `--sans-youtube` (Instagram + TikTok). Le week-end, L'hebdo garde YouTube. Si le Focus n'est pas fait un jour, rien ne part sur YouTube ce jour-là. **Exception du lundi 21/12 seulement** (bandeau en tête de fichier) : Focus 12h30 en `--sans-youtube`, Journal de 18h sur YouTube. Buffer compte 1 Short par 24 h glissantes : ne jamais programmer deux posts YouTube à moins de 24 h d'écart.
- **Story Instagram** après chaque Journal et Focus (voir § 5), au plus un « Le saviez-vous ? » par jour, sur le Focus.
- **Journal à 60 s maximum** (décision de Yohann du 16/12, CONSIGNES.md) : gardé, les reels Journal Instagram sont passés de 84 à 117 vues.
- **Choix du sujet du Focus, semaine de Noël** : à force égale, préférer l'info pratique des fêtes (trafic et grèves des 23-24/12 et du 31/12, météo, prix, ce qui change au 1er janvier 2027) ou une décision politique/judiciaire qui touche la vie des gens. Le hook dit la conséquence et la date (« Trains du 23 décembre : … »). Le Focus « ce qui change au 1er janvier 2027 » est à garder pour le 29, 30 ou 31/12 (sources officielles : service-public.fr, economie.gouv.fr).
- **Titres Focus** : garder « FOCUS · » en tête de la légende, mais le hook (titre YouTube/TikTok) commence par le mot-clé recherché, pas par un emoji (§ 4).
- **Expérience de la semaine (21-27/12)** : Focus « pratique des fêtes » contre Focus « politique/justice ». Noter dans le JSON du Focus `"experience": "pratique"` ou `"politique"` (champ ignoré par le rendu) et comparer les vues YouTube et TikTok au bilan du 27/12. Expérience précédente (YouTube au Focus, Journal 60 s) : conclue, réglages gardés.
<!-- REGLAGES:FIN -->

## 3. Accroches (hook, accroche_dite, écran d'accroche)
- **L'info qui touche le plus de monde en premier**, dite avec sa conséquence concrète : « Grève Air France du 17 au 26 décembre : vos vols de Noël menacés » plutôt que « Air France : préavis de grève ».
- Formules qui marchent en actu courte : chiffre fort en tête (« 7 tonnes de cocaïne… »), « ce qui change pour vous », date ou échéance (« dès mardi », « au 1er janvier »), nom connu + verbe d'action. Toujours strictement factuel, jamais de faux suspense ni de question piège.
- Sujet sensible (décès, attentat, catastrophe) : accroche sobre, sans effet.
- Entre deux infos de même force, préférer pour le hook celle qui a une conséquence pratique (prix, transports, argent, école, santé).

## 4. Titres, légendes et hashtags (recherche YouTube et TikTok)
Les gens tapent des mots-clés : le titre et la 1re ligne doivent contenir **les mots exacts qu'on chercherait** (nom propre, objet, année).
- **Titre YouTube et TikTok (= hook passé à buffer_wcd.py)** : mot-clé principal au début, ≤ 70 caractères, avec l'année ou la date si la recherche s'y prête (« Prime de Noël 2026 : versée dès mardi »). Pas d'emoji dans le hook.
- **1re ligne de la légende** = le hook ; **2e ligne** = une phrase de recherche avec la date en toutes lettres, ex. « Les infos du lundi 14 décembre 2026 en 60 secondes 👇 » (dire la vraie durée, jamais « en une minute » si la vidéo dure plus).
- Puis les lignes de rubriques et les sources (CONSIGNES.md § 8), et **une question simple pour faire réagir** en fin de légende, sur le sujet du hook (« Vous partez en vacances pendant la grève ? »). Jamais de question sur un sujet sensible.
- **Hashtags : 4 à 5**, en fin de légende : `#actu` + `#infos` + 2 ou 3 hashtags du sujet du hook (nom propre ou mot recherché : `#airfrance`, `#greve`, `#budget2027`). Pas de hashtags génériques à rallonge (`#fyp`, `#viral`).
- TikTok lit le texte de la légende pour la recherche : les mots-clés doivent y être écrits en clair, pas seulement en hashtag.

## 5. Story Instagram (nouveau format, automatique)
Après chaque Journal (8h30 et 18h) et chaque Focus :
1. `python3 -I pipeline/story.py <dossier>/journal.json <dossier>/story.png` (ou `focus.json`), regarder l'image, la pousser sur main avec le reste.
2. `python3 -I pipeline/buffer_wcd.py story <dossier> <heure de la vidéo + 5 min>` (Journal 8h30 : après le « ok » de Yohann, comme la vidéo ; `--essai` avant).
- La story reprend le hook et les rubriques du jour et renvoie vers la vidéo du profil. Option **« Le saviez-vous ? »** : ajouter au JSON `"saviez_vous": {"texte": "<fait chiffré tiré d'un article source, ≤ 120 caractères>", "source": "<média>"}` ; à utiliser au plus une fois par jour, sur le Focus de préférence.
- Une story compte dans les 10 posts programmés du plan gratuit : si la limite est atteinte, sauter la story (jamais la vidéo).
- Sondages et quiz : les stickers interactifs ne passent pas par l'API. Les proposer à Yohann dans le résumé hebdo s'il veut en poser à la main.

## 6. Ce que Yohann fait à la main (proposé, jamais automatisé)
- **Épingler 3 publications** sur Instagram et TikTok : la vidéo la plus vue de la semaine (au 20/12 : Focus Le Pen du 17/12), le dernier Journal, et un Focus fort. Le bilan hebdo dit lesquelles.
- Répondre aux commentaires : le bilan hebdo prépare des réponses courtes s'il y a des commentaires.

## 7. Veille des tendances (à chaque bilan hebdo)
- Regarder ce qui marche cette semaine dans l'actu courte en français (HugoDécrypte, Brut, franceinfo, Le Monde, Konbini sur TikTok/Reels/Shorts) : formats, accroches, sujets qui font des vues. S'en inspirer pour l'emballage, jamais copier un texte ni une image.
- Repérer les sujets de saison très recherchés et les placer en Focus quand une actu les porte. **Fin décembre : « ce qui change au 1er janvier 2027 » (prix, salaires, impôts, transports)**, bilans de l'année, fêtes (grèves, météo, trafic). Début janvier : soldes, galette, bonnes résolutions chiffrées.
- Pratiques de référence des médias jeunes (sources du 16/12/2026 : Metricool, comparatif Shorts/Reels/TikTok ; dossiers VL Média et The Media Leader sur HugoDécrypte) : sous-titres à l'écran, première seconde lisible sans le son, une info = une vidéo, ton clair et neutre, série récurrente à heure fixe.

## 8. Le bilan hebdo (tâche du dimanche 20h17, nouveau fil à chaque run)
1. `python3 -I pipeline/bilan.py 7 > bilans/<AAAA-MM-JJ>.md` (statistiques Buffer des 7 derniers jours) ; ajouter en tête les abonnés par réseau si le connecteur Metricool est disponible (lecture seule : IGEV01, TKEV07, YTEV01, brandId 8562142 ; ne jamais publier avec Metricool).
2. Comparer avec le bilan précédent : réseau, format, créneau, top/flop, expérience en cours.
3. **Appliquer seul** les ajustements d'emballage et de diffusion, uniquement dans la partie « Réglages appliqués » (§ 2) et, si besoin, §§ 3 à 7 de ce fichier : accroches, titres, légendes, hashtags, réseau d'une vidéo, story, une nouvelle expérience par semaine au plus. Pousser sur main (commit « Bilan hebdo du <date> »).
4. **Ne jamais changer seul** la charte ni CONSIGNES.md (rubriques, ordre, durée, DA, musique, voix, validation du Journal de 8h30, rythme de publication) : si les chiffres montrent un vrai problème, le proposer à Yohann dans le résumé.
5. Résumé court pour Yohann : abonnés (évolution), 3 chiffres clés, ce qui a changé, l'expérience de la semaine, posts à épingler, réponses aux commentaires préparées, propositions éventuelles.
