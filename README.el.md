# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | Ελληνικά | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Ο σκύλος τρέχει και εξαφανίζεται μόλις πατήσετε παύση.** Το Optical Illusion Video είναι μια δεξιότητα για πράκτορες τεχνητής νοημοσύνης. Δημιουργεί οπτικές ψευδαισθήσεις κίνησης, αντίστροφης περιστροφής, προοπτικής, χρώματος και μοτίβων. Και τα δύο γλωσσικά πακέτα έχουν έκδοση `1.0.0`.

**[Δείτε το αρχικό βίντεο με τον σκύλο και πατήστε παύση](skills/optical-illusion-video-en/examples/running-dog.mp4)**

Στη δική μας εκδοχή οι χρωματιστές πινελιές ακολουθούν τα οστά του σκύλου ενώ το φόντο κινείται προς τα αριστερά. Τα χρώματα, τα μεγέθη και η πυκνότητα των πινελιών είναι παρόμοια. Η κοινή κίνηση αποκαλύπτει το περίγραμμα. Με την παύση χάνεται αυτό το στοιχείο.

## Γρήγορη εκκίνηση

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Επιλέξτε ένα γλωσσικό πακέτο. Ζητήστε από τον πράκτορα να διαβάσει το `SKILL.md` ή αντιγράψτε ολόκληρο τον φάκελο στον κατάλογο δεξιοτήτων της εφαρμογής, για παράδειγμα στο `~/.codex/skills/` για το Codex. Διατηρήστε μαζί τα σενάρια εντολών, το υλικό αναφοράς και τα παραδείγματα.

Μπορείτε επίσης να ζητήσετε από τον πράκτορα να εγκαταστήσει τη δεξιότητα.

```text
Εγκατάστησε τη δεξιότητα από τη διεύθυνση https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en στο τρέχον αποθετήριο ή στον τρέχοντα χώρο εργασίας.
```

Δοκιμάστε το παρακάτω αίτημα σε μια συνεδρία που υποστηρίζει δεξιότητες.

```text
$optical-illusion-video-en
Δημιούργησε ένα βίντεο MP4 διάρκειας 15 δευτερολέπτων σε 16:9, 1080p και 60 καρέ ανά δευτερόλεπτο με ένα άλογο που καλπάζει.
```

Μπορείτε επίσης να δώσετε μόνο το όνομα της δεξιότητας. Ο πράκτορας ρωτά για **το εφέ και την κίνηση, τις ρυθμίσεις βίντεο και τα εργαλεία δημιουργίας εικόνων**, παρουσιάζει το αρχικό βίντεο και τις επιλογές και επιβεβαιώνει τον τίτλο και την έκδοση. Μπορείτε να επιλέξετε MCP, άλλη δεξιότητα ή να παραλείψετε τη δημιουργία εικόνων. Για έλεγχο προσθέστε «Δείξε μου πρώτα τις στάσεις του σκελετού και περίμενε την έγκρισή μου πριν από την απόδοση».

## Από τον σκελετό στο βίντεο

Στο παράδειγμα του αλόγου η v3 στερεώνει τις πινελιές στις τοπικές συντεταγμένες κάθε οστού. Η v4 προσθέτει σταθερά μήκη, αντίστροφη κινηματική και περιορισμούς επαφής των οπλών με το έδαφος. Ο πίνακας και η τελική απόδοση χρησιμοποιούν την ίδια συνάρτηση στάσης. Το τιρκουάζ δείχνει την κοντινή πλευρά, το πορτοκαλί τη μακρινή και το λευκό τη σπονδυλική στήλη και την ουρά. Ελέγξτε τον κύκλο πριν συνδέσετε τις υφές, δοκιμάσετε ένα απόσπασμα και ελέγξετε το τελικό βίντεο.

[Σκελετός και τοπικές υφές στην v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Στάσεις και επαφή των οπλών στην v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Στάσεις και επαφή των οπλών στην v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Απαιτούνται Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe και libx264. Εκτελέστε τις εντολές στον ριζικό κατάλογο του αποθετηρίου για να ελέγξετε τις εξαρτήσεις και την επόμενη έκδοση χωρίς εγγραφή αρχείων. Αφαιρέστε το `--check-only` για να γίνει προσπάθεια εγκατάστασης όσων λείπουν.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Αρχεία και εκδόσεις

Κάθε έργο αποθηκεύεται στο `output/{video_title}/`. Το υλικό, τα σενάρια εντολών, οι δοκιμές και οι διαγνωστικοί έλεγχοι ταξινομούνται ανά έκδοση από την `v1`. Το παράδειγμα δείχνει τοπικά αρχεία. Τα παραγόμενα βίντεο και το ιστορικό τους παραμένουν εκτός αποθετηρίου.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Αποθετήρια του έργου

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Άδεια χρήσης

Έργο του [shines77](mailto:gz_shines@msn.com) με [άδεια MIT](LICENSE).
