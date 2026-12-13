# Publication via Indiepost (à partir du 8/12/2026)

> **CARROUSELS EN PAUSE (décision de Yohann, 10/12/2026)** : ne publier AUCUN carrousel Instagram (brief 8h30, récap 18h30, chiffre 10h30), ni via Indiepost ni autrement, jusqu'à nouvel ordre. Raison : Indiepost reçoit une erreur Instagram (subcode 2207085) alors que le carrousel est bien publié, puis il le renvoie : chaque carrousel sortait en double, ce qui ressemble à du spam pour Instagram. On continue à rédiger et pousser les slides dans le dépôt (le brief et le récap servent à choisir les sujets des Flash), mais on ne crée pas le post. Les Flash vidéo (Instagram Reel + TikTok + YouTube) continuent normalement. Dans le résumé de fin de run, écrire « carrousel non publié (pause) ».

> **Priorité (8/12/2026)** : les textes des tâches planifiées parlent encore de Metricool, `getScheduledPosts` et `plannerUrl`. C'est obsolète : Metricool n'est plus utilisé. Ces fichiers priment : publier via Indiepost (pipeline/PUBLICATION.md), vérifier les doublons avec `list_posts`, donner les `postGroupId` dans le résumé.

Décision de Yohann (8/12/2026) : Metricool (plan gratuit) refuse tout depuis le 8/12 à 12h30 (« You have reached your Metricool account limit »). **Toute publication passe désormais par Indiepost** (connecteur Indiepost MCP, outils `mcp__Indiepost_MCP__*`). Ne plus créer de post dans Metricool.

Compte Indiepost : workspace « Default », comptes reliés Instagram @worldcut_daily, TikTok @worldcut_daily, YouTube @worldcut_daily. Fuseau : Europe/Paris (UTC+1 en hiver, UTC+2 en été). Plan gratuit : 4 comptes maximum, **30 posts API/MCP par mois**, comptés par groupe de posts (un `create_post` vers 3 réseaux = 1 ; une relance = 1 de plus). D'où le rythme d'une publication par jour depuis le 12/12/2026 (voir CONSIGNES.md).

## 0. Vérifier le connecteur (à chaque run)
`list_accounts` : le workspace doit lister instagram, tiktok et youtube connectés (username worldcut_daily). Si la liste est vide ou s'il manque un réseau : **ne rien publier ailleurs** (ni Metricool, ni autre outil), terminer le rendu et le push, et écrire dans le fil que le connecteur Indiepost n'est pas relié au bon compte (Yohann doit mettre dans le connecteur une clé API créée dans Indiepost > AI & API).

## 1. Envoyer un fichier (vidéo ou image) dans la médiathèque
Pour chaque fichier, dans l'ordre :
1. `init_media_upload` avec `filename`, `mimeType` (`video/mp4` ou `image/png`) et `size` = taille exacte en octets (`stat -c %s <fichier>`).
2. Envoyer les octets depuis le shell, dans les 10 minutes :
   `curl -sS --fail -X PUT -H "Content-Type: <mimeType>" --upload-file <fichier> "<upload.url>"`
   (l'hôte `*.r2.cloudflarestorage.com` est joignable ; `www.indiepost.app` ne l'est pas depuis le shell, tout le reste passe par le connecteur).
3. `confirm_media_upload` avec le `mediaId`.
Si le résultat de `init_media_upload` dit `"duplicate": true`, le fichier est déjà dans la médiathèque : réutiliser le `mediaId` sans renvoyer.

## 2. Créer le post
`create_post` avec `workspaceId` du §0, `caption`, `mediaIds`, `platforms`, et `scheduledAt` = heure du créneau en ISO avec décalage (ex. `2026-12-09T08:00:00+01:00`), ou `when: "now"` (publication sous ~5 min). Toujours passer un `idempotencyKey` stable, ex. `wcd-2026-12-09-flash-0800`, pour qu'une relance ne crée pas de doublon.

- **Vidéo (Journal, Focus, L'hebdo)** : un seul post vers les 3 réseaux. `idempotencyKey` = `wcd-<AAAA-MM-JJ>-<format>-<HHMM>`.
  - `platforms`: `["instagram","tiktok","youtube"]`
  - `caption` = légende Instagram complète (1re ligne = le hook ; 2-4 lignes de résumé ; « Source : <média> <lien complet> » ; « Suis @worldcut_daily pour l'actu en quelques secondes » ; 3 à 5 hashtags ciblés). Elle sert aussi de texte TikTok et de description YouTube.
  - `instagram`: `{"format":"reel"}`
  - `tiktok`: `{"privacyLevel":"PUBLIC_TO_EVERYONE","title":"<hook>","allowComment":true,"allowDuet":true,"allowStitch":true}`
  - `youtube`: `{"format":"short","title":"<hook ≤ 90 car.> #shorts","privacyStatus":"public","madeForKids":false}`
- **Carrousel (Journal, Focus, L'hebdo)** : Instagram seul.
  - `platforms`: `["instagram"]`, `instagram`: `{"format":"post"}`, `mediaIds` = les PNG dans l'ordre (01, 02, …), `caption` = legende.txt.
- **Alerte (VEILLE.md)** : comme un Flash, avec `when: "now"` et une légende qui commence par « 🔴 ».

Ensuite `get_post` avec le `postGroupId` : chaque réseau doit être `pending`/`scheduled` (ou `posted`). Si un réseau est en erreur, le signaler dans le fil ; si c'est YouTube seul, ne pas insister.

## 3. Anti-doublon
Avant de créer : `list_posts` avec `from`/`to` = début et fin de la journée (Europe/Paris). La liste montre les posts programmés et publiés du jour. Ne pas recréer un créneau déjà présent (même heure, même format). Compléter avec les dossiers `<AAAA-MM-JJ>-*` du dépôt.
Ne jamais supprimer (`delete_post`) un post qu'on n'a pas créé dans le run.

## Historique
- Jusqu'au 8/12/2026 à 12h : Metricool (blogId 8562142). Les posts Metricool du 8/12 à 18h et 18h30 ont été passés en brouillon et refaits dans Indiepost.
