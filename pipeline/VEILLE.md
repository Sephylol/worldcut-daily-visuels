# Veille « grosse actu » @worldcut_daily

> **21/12/2026 : formule « l'actu en 20 secondes » (CONSIGNES.md).** L'alerte est un Focus de 30 à 40 s au nouveau format (`"titre"`, `"voix_fin"`, 1re phrase = le fait), publié avec `--maintenant --sans-youtube` (YouTube est réservé au Flash de 18h30). Si l'alerte tombe entre 16h et 18h, elle peut devenir la vidéo de 18h30 à la place (le run du soir la verra dans `buffer_wcd.py posts`).

> **Priorité (13/12/2026)** : les textes des tâches planifiées parlent encore de Metricool ou d'Indiepost. C'est obsolète : tout passe par **Buffer** via `pipeline/buffer_wcd.py` (pipeline/PUBLICATION.md ; jamais le connecteur Buffer), anti-doublon avec `buffer_wcd.py posts`, `id` des posts Buffer dans le résumé.

Demande de Yohann (8/12/2026) : même si le planning est fixé, quand un très gros sujet d'actualité tombe, on publie un **Flash en priorité**, hors planning, sur Instagram (Reel), TikTok et YouTube Shorts. Publié sans validation (Yohann, 6/12).

Une tâche planifiée lance une passe de veille **toutes les 3 heures de 7h17 à 22h17 (heure de Paris), 7 jours sur 7**. Chaque passe doit être courte : dans 95 % des cas, la bonne réponse est « rien de majeur, on ne publie rien ».

> **BUZZ (Yohann, 21/12/2026)** : à chaque passe, en plus de la grosse actu, chercher **un clip viral du moment** à reprendre en court extrait (format « Buzz », procédure complète : **pipeline/BUZZ.md**). 1 Buzz maximum par jour, Instagram + TikTok seulement. Une passe peut donc publier : rien (cas le plus fréquent), une alerte, un Buzz, ou les deux. Le seuil et les interdits de BUZZ.md s'appliquent ; pour un Buzz, la règle « aucune image sur les sujets sensibles » est remplacée par les garde-fous de BUZZ.md § 3-4 (avertissement, extrait court, flous).

## 1. Regarder (5 minutes maximum)
Avec Firecrawl (`firecrawl_scrape`, `maxAge: 0`) :
- https://www.franceinfo.fr/en-direct/ (le Live : les entrées les plus récentes, mots-clés en `#`, mentions « ALERTE » / « INFO FRANCEINFO ») ;
- https://www.lemonde.fr/ (la une et les directs ouverts) ;
- en complément si besoin : `firecrawl_search` sur le sujet candidat (AFP, Reuters, AP, BFMTV, Le Figaro, Libération, BBC).

## 2. Le seuil : un sujet est une « grosse actu » seulement si les 4 conditions sont vraies
1. **Frais** : le fait est tombé il y a moins de 3 heures (ou il est en train de se produire).
2. **Confirmé** : publié par au moins 2 médias reconnus, dont au moins un en titre principal (une de franceinfo ou du Monde, alerte, direct ouvert). Une seule source, « selon nos informations » non repris, rumeur ou réseaux sociaux = non.
3. **Majeur** : il entre dans une de ces catégories.
   - Décès d'une personnalité connue de tous (chef d'État, figure historique, star mondiale ou nationale de premier plan).
   - Attentat, catastrophe naturelle ou accident avec un bilan lourd, ou qui touche la France directement.
   - Pouvoir : démission ou renversement d'un gouvernement, d'un Premier ministre, d'un président ; dissolution ; résultat d'une élection nationale majeure ; « première historique » (ex. un parti qui accède pour la première fois au pouvoir).
   - Guerre : déclenchement, escalade majeure, cessez-le-feu ou accord de paix.
   - Économie : choc immédiat pour des millions de personnes (krach, faillite géante, mesure qui s'applique tout de suite à tous les Français).
   - Vie quotidienne : alerte rouge météo étendue, grève générale massive, panne géante, décision sanitaire nationale.
   - Sport : exploit historique (titre mondial ou olympique de la France, record du monde majeur).
4. **Nouveau pour nous** : le sujet n'a pas déjà été publié ou programmé aujourd'hui (voir §3).

Ne déclenchent PAS une alerte : une annonce attendue, un fait divers local même tragique, une petite phrase politique, un sondage, un procès qui s'ouvre, un résultat sportif ordinaire, un sujet « important » mais qui peut attendre le prochain Flash du planning.
**Dans le doute, on ne publie pas.** Le planning existant couvrira le sujet s'il le mérite.

Garde-fous anti-spam : 1 alerte maximum par passe, **2 maximum par jour**, et au moins 3 heures entre deux alertes (sauf événement d'une ampleur exceptionnelle, type attentat en France ou décès d'un chef d'État).

## 3. Anti-doublon
- `python3 -I pipeline/buffer_wcd.py posts <AAAA-MM-JJ>` sur la journée (Europe/Paris) : posts programmés et publiés du jour. Lire les légendes.
- Dossiers du jour dans le dépôt : `<AAAA-MM-JJ>-*` (brief, flash, recap, chiffre, **alerte**). Lire les `hook` et `phrases`.
- Si le sujet est déjà couvert : pas d'alerte. Si un Flash du planning est programmé dans les 60 minutes ET porte déjà sur ce sujet : pas d'alerte. Si un Flash du planning est programmé dans l'heure sur un AUTRE sujet, on publie quand même l'alerte (ne jamais modifier ni supprimer un post programmé).
- Compter les alertes du jour : dossiers `<AAAA-MM-JJ>-alerte-*`.

## 4. Produire le Flash d'alerte (CONSIGNES.md, sections « Écrire un Flash » et étape 7)
- Scraper au moins 2 articles et ne garder QUE les faits qu'ils confirment. Bilans humains : chiffres officiels uniquement, dits comme « bilan provisoire » avec l'heure ou la source (« selon la préfecture »).
- Dossier `<AAAA-MM-JJ>-alerte-<HHMM>/` (HHMM = heure de publication), `flash.json` au format Focus (`"format": "focus"`, `"rubrique"` = une des 6 rubriques de CONSIGNES.md, 6 à 8 phrases), hook factuel ≤ 45 caractères.
- **Sujet sensible** (attentat, victimes, décès, catastrophe, violences) : ni `"visuals"` ni `"photos"` (fond DA sans image), ton sobre, pas de chiffre racoleur dans le hook. Jamais de photo d'une personne identifiable, jamais d'image générée par IA.
- Rendu : `python3 -I pipeline/flash.py <dossier>/flash.json <dossier>/reel.mp4 <seed>`. Vérifier la planche et 2 images extraites. Puis `python3 -I pipeline/voix.py --verifier <dossier>/reel.mp4 <dossier>/flash.json` : publier seulement s'il affiche `OK`. Commit + push de `flash.json` et `reel.mp4` sur main, vérifier l'URL raw (200).

## 5. Publier tout de suite
Via Buffer, procédure pipeline/PUBLICATION.md : `python3 -I pipeline/buffer_wcd.py video <dossier> <heure> "🔴 <hook>" --maintenant` (légende dans `<dossier>/legende.txt`). Légende : 1re ligne = « 🔴 » + hook, puis 2-4 lignes, « Source : <médias> <liens complets> », « Suis @worldcut_daily pour l'actu en quelques secondes », 3-5 hashtags ciblés. Vérifier le statut de chaque post ; si un seul réseau échoue (souvent YouTube), ne pas insister et le signaler.

## 6. Résumé de fin de passe
- Rien de majeur : une ligne (« Veille 14h : rien au-dessus du seuil ; sujet le plus fort vu : … »). Ne rien committer.
- Buzz : une ligne même quand rien n'est publié (« Buzz : rien de viral et vérifié » ou « Buzz : <sujet> écarté, raison »). Buzz publié : le sujet, le post X repris, les sources, les `id` Buffer et l'état de chaque réseau.
- Alerte publiée : le sujet, les sources, l'heure, les `id` des posts Buffer et l'état de chaque réseau.
- Blocage (connecteur, rendu, push) : ne rien publier de bancal et expliquer ce qui a bloqué.
