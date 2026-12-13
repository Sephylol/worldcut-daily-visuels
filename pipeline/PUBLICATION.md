# Publication via Buffer (à partir du 13/12/2026)

> **Décision de Yohann (13/12/2026)** : toute la publication passe par **Buffer** (connecteur Buffer, outils `mcp__Buffer__*`). **Indiepost et Metricool ne sont plus utilisés** : ne plus y créer, modifier ni supprimer de post. Les textes des tâches planifiées qui parlent de Metricool ou d'Indiepost sont obsolètes : ce fichier prime.

> **CARROUSELS EN PAUSE (décision de Yohann, 10/12/2026)** : ne publier AUCUN carrousel Instagram jusqu'à nouvel ordre de Yohann. La pause venait d'un bug Indiepost (carrousels publiés en double) ; Buffer gère les carrousels, mais on ne les reprend que sur décision de Yohann. On continue à rendre et pousser les slides dans le dépôt. Dans le résumé de fin de run, écrire « carrousel non publié (pause) ».

Compte Buffer : organisation « My organization » (`organizationId` 6b114b61b22a5bc8aa06b173), fuseau Europe/Paris (UTC+1 en hiver, UTC+2 en été). Plan gratuit : 3 chaînes maximum, 10 posts programmés à l'avance. Pas de quota mensuel de publication. Un post Buffer = une chaîne : une vidéo vers 3 réseaux = 3 `create_post`.

## 0. Vérifier les chaînes (à chaque run)
`list_channels` avec l'`organizationId` ci-dessus. Il faut **trois chaînes WorldCut Daily** connectées (`isDisconnected: false`) : `instagram` (@worldcut_daily), `tiktok` (WORLDCUT DAILY / worldcut_daily) et `youtube` (WorldCut Daily). Reconnaître chaque chaîne à son `service` ET à son nom (contient « worldcut »). Ne jamais deviner un `channelId` : reprendre ceux renvoyés par `list_channels`.

**Ne JAMAIS publier sur une chaîne qui n'est pas WorldCut Daily** (par exemple « Retiens Ce Nom » / retienscenom, vyral452, VYRALCLUB : autres projets de Yohann, ne pas y toucher). S'il manque une chaîne WorldCut Daily : publier sur celles qui sont présentes, ne rien publier ailleurs (ni Indiepost, ni Metricool), et écrire dans le fil quelle chaîne manque (Yohann doit la relier dans Buffer). Si aucune n'est présente : terminer le rendu et le push, et le signaler.

## 1. Envoyer la vidéo (ou les images) dans Buffer
Le dépôt est public : passer par l'URL raw, après le push sur main (vérifier qu'elle répond 200).
- `upload_asset` avec `organizationId`, `url` = `https://raw.githubusercontent.com/Sephylol/worldcut-daily-visuels/main/<dossier>/reel.mp4` et `name` = `<dossier>.mp4`.
- Si le statut est `processing`, rappeler `list_assets` avec l'`id` toutes les ~20 s jusqu'à `ready` (`failed` : renvoyer une fois).
- Un seul envoi par fichier : le même `id` sert pour les 3 chaînes.
- Solution de secours si l'URL ne passe pas : `upload_asset` avec `file` = `{name, size}` (`stat -c %s <fichier>`), puis `curl --fail-with-body -X PUT --data-binary "@<fichier>" "<upload.url>"`.

## 2. Créer les posts
Trois `create_post`, un par chaîne, avec `schedulingType: "automatic"`, `mode: "customScheduled"` et `dueAt` = heure du créneau avec décalage (ex. `2026-12-14T18:00:00+01:00`, toujours dans le futur : si l'heure est passée, programmer 10 min plus tard). Pour une alerte (VEILLE.md) : `mode: "shareNow"` sans `dueAt`.
`assets` = `[{"video": {"id": "<id>"}}]`. `text` = légende complète (1re ligne = le hook ; le reste selon CONSIGNES.md étape 8 ; « Suis @worldcut_daily pour l'actu en quelques secondes » ; 3 à 5 hashtags).

- **Instagram** : `metadata.instagram` = `{"type": "reel", "shouldShareToFeed": true}`.
- **TikTok** : `metadata.tiktok` = `{"title": "<hook>"}`.
- **YouTube** : `metadata.youtube` = `{"type": "short", "title": "<hook ≤ 90 car.> #shorts", "categoryId": "25", "privacy": "public", "madeForKids": false}` (25 = Actualités et politique).
- **Carrousel** (en pause, voir plus haut) : Instagram seul, `assets` = les PNG dans l'ordre (`{"image": {"id": ..., "metadata": {"altText": "<titre de la slide>"}}}`), `metadata.instagram` = `{"type": "post", "shouldShareToFeed": true}`.

Noter l'`id` de chaque post créé. Si une chaîne refuse, relancer une fois ce post seul (pas les autres). Si elle refuse encore, le signaler dans le fil ; si c'est YouTube seul, ne pas insister.

## 3. Anti-doublon
Avant de créer : `list_posts` avec `organizationId`, les `channelIds` WorldCut Daily, `dueAt` = début et fin de la journée (Europe/Paris), `status` = `["scheduled","sending","sent","error"]`. Ne pas recréer un créneau déjà présent sur une chaîne (même heure, même format). Compléter avec les dossiers `<AAAA-MM-JJ>-*` du dépôt.
Ne jamais modifier ni supprimer (`delete_post`) un post qu'on n'a pas créé dans le run.

## 4. Résumé
Donner, pour chaque réseau, l'`id` du post Buffer, l'heure programmée et son statut (`scheduled`, `sent` ou l'erreur).

## Historique
- 4/12 au 8/12/2026 12h : Metricool (blogId 8562142), abandonné (limite du plan gratuit).
- 8/12 au 13/12/2026 : Indiepost, abandonné (30 posts API par mois sur le plan gratuit, carrousels en double).
- Depuis le 13/12/2026 : Buffer.
