> **LUNDI 21/12/2026 SEULEMENT (Yohann, 20/12)** : L'hebdo du 20/12 a été renvoyé sur YouTube à 14h44 (refusé à 10h, limite Buffer). Buffer semble compter 1 Short par 24 h glissantes, donc **ce lundi le Focus de 12h30 part avec `--sans-youtube`** et c'est le **Journal de 18h qui part sur YouTube** (sans `--sans-youtube`). Le Journal de 8h30 reste sans YouTube. Instagram et TikTok inchangés. Dès le mardi 22/12, règle normale (YouTube = Focus 12h30).

# Croissance @worldcut_daily (autopilote, validé par Yohann le 16/12/2026)

Objectif : gagner des abonnés sans toucher à la charte (6 rubriques dans l'ordre, DA rouge/noir, sommaire, outro, fond « ambiance TV », pas d'image sur les sujets sensibles, voix vérifiée, aucune info inventée). Ce fichier règle **l'emballage et la diffusion** : accroches, titres, légendes, hashtags, horaires, réseau par vidéo, stories. Il s'applique à **tous les runs** (Journal, Focus, L'hebdo, veille) en complément de CONSIGNES.md et PUBLICATION.md.

**Interdits absolus** : aucun like, follow, commentaire ou message automatisé depuis le compte (Instagram a déjà restreint l'activité le 8/12, TikTok bloque la navigation automatisée). Pour les réponses aux commentaires et les messages de collaboration : préparer des textes pour Yohann, qu'il envoie lui-même. Jamais le connecteur Buffer de Claude (autre compte) : seulement `pipeline/buffer_wcd.py`.

## 1. Ce que disent les chiffres (bilan du 16/12/2026, `bilans/2026-12-16.md`)
- **Abonnés au 15/12** : YouTube 19, TikTok 13, Instagram 6. YouTube a apporté la moitié des abonnés (+18 du 9 au 12/12).
- **YouTube = notre meilleur réseau** : 654 vues en moyenne par Short, contre 279 sur TikTok et 94 sur Instagram (carrousels compris).
- **Les vidéos courtes à une seule info font plus de vues partout** : YouTube 720 vues (Flash/alerte, 20-40 s) contre 435 (Journal, 60-88 s) ; TikTok 302 contre 228 ; Instagram 154 contre 84.
- **Ce qui marche : l'info pratique qui change le quotidien.** Grève Air France à Noël = 1 224 vues et 28 partages sur Instagram (notre seul post vraiment partagé), places à la fac, rachat de M6, changement de Premier ministre en Israël. Ce qui marche moins : climat/science (banquise : 211 vues TikTok), sujets sans conséquence directe.
- **Carrousels Instagram : 2 vues en moyenne** (11 publiés). Ils ne touchent presque personne ; **supprimés le 18/12/2026 par Yohann** (« ça fait 0 vues ») : sur Instagram on ne publie plus que la vidéo (reel) et la story. Ne pas les reproposer dans les réglages hebdo.
- **Horaires** : pas d'écart net sur YouTube et TikTok ; sur Instagram, le soir (18h) fait 142 vues contre 60 le matin. On garde le planning.

## 2. Réglages appliqués (mis à jour chaque semaine par le bilan du dimanche)
<!-- REGLAGES:DEBUT : seule partie que la tâche hebdo modifie toute seule -->
- **Semaine du 16 au 22/12/2026**
- **Le créneau YouTube du jour (Buffer gratuit = 1 Short/jour) va au Focus de 12h30 en semaine**, plus au Journal de 8h30 : une vidéo à une seule info, plus courte, qui marche mieux sur YouTube. Le run du soir publie donc le Journal de 8h30 avec `--sans-youtube` (Instagram + TikTok). Le Journal de 18h reste Instagram + TikTok. Le week-end, L'hebdo garde YouTube. Si le Focus n'est pas fait un jour, rien ne part sur YouTube ce jour-là (ne pas reprogrammer le Journal). Le 16/12, le Journal de 8h30 était déjà programmé sur YouTube : le changement joue à partir du Journal du 17/12.
- **Story Instagram** après chaque Journal et Focus (voir § 5).
- **Journal à 60 s maximum** (décision de Yohann du 16/12, CONSIGNES.md), dès le Journal du soir du 16/12.
- Expérience en cours : YouTube Focus contre Journal, et Journal de 60 s contre 75-88 s. À comparer dans le bilan du 20/12.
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
- **Épingler 3 publications** sur Instagram et TikTok : la vidéo la plus vue de la semaine (aujourd'hui : grève Air France), le dernier Journal, et un Focus fort. Le bilan hebdo dit lesquelles.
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
