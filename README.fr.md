# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | Français | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Le chien court, puis disparaît dès que vous mettez la vidéo en pause.** Optical Illusion Video est une compétence pour agents IA qui permet de créer des illusions de mouvement, de rotation inversée, de perspective, de couleur et de motif. Les deux éditions sont en version `1.0.0`.

**[Lancer la vidéo originale du chien, puis la mettre en pause](skills/optical-illusion-video-en/examples/running-dog.mp4)**

Dans notre reconstitution, les traits colorés du chien suivent son squelette tandis que le fond défile vers la gauche. Leurs couleurs, tailles et densités se ressemblent. Le mouvement commun des traits dessine la silhouette. Cet indice disparaît à l’arrêt.

## Prise en main

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Choisissez une édition. Demandez à votre agent de lire son fichier `SKILL.md` ou copiez le dossier complet dans le répertoire des compétences, par exemple `~/.codex/skills/` pour Codex. Conservez les scripts, références et exemples.

Vous pouvez aussi demander à votre agent d’installer la compétence.

```text
Installe la compétence disponible à l’adresse https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en dans le dépôt ou l’espace de travail actuel.
```

Essayez cette demande dans une session compatible.

```text
$optical-illusion-video-en
Crée une vidéo MP4 de 15 secondes au format 16:9, en 1080p à 60 images par seconde, montrant un cheval au galop.
```

Vous pouvez aussi saisir uniquement le nom de la compétence. L’agent vous interroge sur **l’effet et l’action, les paramètres vidéo et les outils de génération d’images**, présente la référence et les options, puis confirme le titre et la version. Vous pouvez choisir MCP, une autre compétence ou vous passer d’images générées. Pour valider les poses, ajoutez « Montre-moi le découpage du squelette et attends mon accord avant le rendu. »

## Du squelette à la vidéo

Dans la v3 du cheval, les traits sont ancrés dans le repère de chaque os. La v4 ajoute des longueurs fixes, la cinématique inverse et les contraintes de contact des sabots. Le rendu et la planche utilisent la même fonction de pose. Le turquoise indique le côté proche, l’orange le côté éloigné et le blanc la colonne et la queue. Vérifiez le cycle complet avant de fixer les textures, de tester un extrait et de contrôler le rendu final.

[Squelette et textures locales de la v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Planche de la v4 et appui des sabots](skills/optical-illusion-video-en/references/gallop-v4.md)

![Planche de la v4 et appui des sabots](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Prérequis : Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe et libx264. À la racine du dépôt, ces commandes vérifient les dépendances et le prochain numéro de version sans écrire de fichiers. Retirez `--check-only` pour tenter d’installer les dépendances manquantes.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Sortie et versions

Chaque projet se trouve dans `output/{video_title}/`. Les ressources, scripts reproductibles, essais et diagnostics sont classés par version à partir de `v1`. Cet exemple illustre les fichiers locaux. Les rendus et leur historique restent hors du dépôt.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Dépôts du projet

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Licence

Projet de [shines77](mailto:gz_shines@msn.com) sous [licence MIT](LICENSE).
