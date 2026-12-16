# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | Français | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Le chien court, puis disparaît dès que vous mettez la vidéo en pause.** Optical Illusion Video est une compétence pour agents IA qui permet de créer des illusions de mouvement, de rotation inversée, de perspective, de couleur et de motif. Les deux éditions sont en version `1.0.0`.

**[Lancer la vidéo originale du chien, puis la mettre en pause](examples/GPT-6.3-Astra-running-dog.mp4)**

Dans notre reconstitution, les traits colorés du chien suivent son squelette tandis que le fond défile vers la gauche. Leurs couleurs, tailles et densités se ressemblent. Le mouvement commun des traits dessine la silhouette. Cet indice disparaît à l’arrêt.

## Prise en main

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Choisissez une édition. Demandez à votre agent de lire son fichier `SKILL.md` ou copiez le dossier complet dans le répertoire des compétences, par exemple `~/.codex/skills/` pour Codex. Conservez les scripts, références et exemples.

Les deux éditions utilisent la [vidéo de référence](skills/optical-illusion-video-en/examples/running-dog.md) du dossier `examples/` de l’espace de travail. La taille et l’empreinte SHA-256 sont vérifiées au premier lancement. Un clone complet fonctionne hors ligne. Si le fichier manque, le script demande le fichier brut sans authentification, d’abord à Gitee pour une demande en chinois simplifié, sinon à GitHub, puis à l’autre site. Ce n’est qu’après trois échecs de téléchargement avec Python que le script vérifie si curl est disponible. Il tente de l’installer si nécessaire, puis réessaie les deux sites avec curl dans le même ordre. Si le téléchargement échoue encore, l’agent fournit les liens vers les dossiers `examples/` des deux dépôts et indique où enregistrer le fichier. Ouvrez l’un de ces dossiers et cliquez sur `GPT-6.3-Astra-running-dog.mp4` pour télécharger la vidéo.

Vous pouvez aussi demander à votre agent d’installer la compétence.

```text
Installe la compétence disponible à l’adresse https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en dans le dépôt ou l’espace de travail actuel.
```

Essayez cette demande dans une session compatible.

```text
$optical-illusion-video-en
Crée une vidéo MP4 de 15 secondes montrant un cheval au galop, au format carré 1:1 (1080x1080) à 60 images par seconde.
```

Vous pouvez aussi saisir uniquement le nom de la compétence. L’agent vous interroge sur **l’effet et le mouvement, les paramètres vidéo, les outils de génération d’images et le choix de la musique**, présente la référence et les options, puis confirme le titre et la version. Vous pouvez choisir MCP, une autre compétence ou vous passer d’images générées. Pour valider les poses, ajoutez « Montre-moi le découpage du squelette et attends mon accord avant le rendu. »

## Format et musique pour la publication

Pour ces illusions dans les fils d’actualité sur mobile, notamment sur X (Twitter, x.com), Douyin, TikTok et Xiaohongshu, nous recommandons le format carré **1:1**. Même sur ordinateur, la largeur de la colonne de lecture de X est limitée. Le carré permet d’afficher l’animal en plus grand. Si le public regarde surtout la vidéo sur ordinateur, par exemple sur Bilibili (bilibili.com), privilégiez le format paysage **16:9**.

Si l’agent compose la musique, il vous fait écouter chaque piste en entier et attend votre accord avant de l’intégrer à la vidéo. Vous pouvez aussi demander une vidéo sans piste audio et ajouter votre propre musique.

AAC · [Chien en course](examples/vanishing-dog-square-v1.aac) · [Cheval au galop](examples/vanishing-gallop-square-v1.aac) · [Guide musical](skills/optical-illusion-video-en/references/bgm.md)

Utilisez `--asset bgm` pour obtenir les deux pistes AAC selon le [guide de téléchargement](skills/optical-illusion-video-en/examples/running-dog.md). Si l’agent prépare la musique, ajoutez `--with-audio` au contrôle préalable pour vérifier l’encodeur AAC. La mention v1 des extraits est indépendante des versions vidéo.

Choisissez une musique de fond (BGM) entraînante au rythme marqué. Faites coïncider les temps forts avec les appuis des pattes ou des sabots et veillez à la continuité du rythme à chaque boucle.

## Du squelette à la vidéo

[Le chien v5](skills/optical-illusion-video-en/references/running-dog.md) reprend le squelette de la v4 avec des traits biseautés. [Le cheval v5](skills/optical-illusion-video-en/references/gallop-v5.md) utilise 38 textures distinctes. Les membres proches passent devant les épaules et les hanches. Pour chaque sabot, le déplacement relatif au fond pendant l’appui détermine la zone de texture à conserver. Les deux exemples se reconstruisent et se vérifient séparément.

Les vidéos bouclent sans rupture par défaut. Si la durée et la vitesse sont incompatibles, l’agent propose plusieurs durées et variations de vitesse. La [planche du chien v4](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) sert aussi à la v5. Cinq foulées de 180 images couvrent 15 secondes. Chacune des 31 parties a sa texture. Seules les limites sont lissées. Vérifiez séparément les contours, les superpositions, les raccords à l’arrêt et la boucle après décodage.

Dans la v3 du cheval, les traits sont ancrés dans le repère de chaque os. La v4 ajoute des longueurs fixes, la cinématique inverse et les contraintes de contact des sabots. Le rendu et la planche utilisent la même fonction de pose. Le turquoise indique le côté proche, l’orange le côté éloigné et le blanc la colonne et la queue. Vérifiez le cycle complet avant de fixer les textures, de tester un extrait et de contrôler le rendu final.

[Squelette et textures locales de la v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Planche de la v4 et appui des sabots](skills/optical-illusion-video-en/references/gallop-v4.md)

![Cheval v5, planche des poses et ordre des calques](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Prérequis : Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe et libx264. À la racine du dépôt, ces commandes vérifient les dépendances et le prochain numéro de version sans écrire de fichiers. Retirez `--check-only` pour tenter d’installer les dépendances manquantes.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Sortie et versions

L’[index des projets](output/README.md) mène aux consignes, paramètres et commandes de chaque version du [cheval](output/vanishing-gallop/README.md) et du [chien](output/vanishing-dog/README.md). Exécutez les scripts archivés pour reproduire une version ou adaptez sa consigne sous un nouveau numéro. La [deuxième consigne de projet](docs/reverse-prompt.md#v2) décrit en chinois et en anglais le parcours de la planche aux deux compétences. La première est conservée.

Git conserve l’index, les README, le code de chaque version, les paramètres nécessaires et une sélection de planches. Les vidéos, essais, caches et ressources reproductibles restent en local. Après clonage, `source/vN/` permet de déterminer le prochain numéro. Une planche approuvée garde son numéro.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (si nécessaire)
    └── vanishing-dog-v1.mp4       (rendu local)
```

## Dépôts du projet

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Licence

Le code et la documentation de [shines77](mailto:gz_shines@msn.com) sont sous [licence MIT](LICENSE). Les deux fichiers AAC sont sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Le titulaire d’origine conserve tous les droits sur le MP4 de référence. Le projet n’accorde aucune licence supplémentaire pour cette vidéo.

[Droits sur les médias](examples/README.md) · [Historique](CHANGELOG.md)
