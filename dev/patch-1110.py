#!/usr/bin/env python3
"""My Hub 1.11.0 - USFT gets a card of its own.

The hub carried five cards: FamTM, SideCut, MeasureT, UJournal and UNote. USFT was on the Other
apps shelf and in the family every app lists, but it was never one of the apps the hub itself
carries - so a phone with USFT installed had no card that opened it.

1.11.0 adds the sixth card. It looks for com.usft.app, which is the id USFT's release APK is signed
under, and falls back to the name the phone shows it by.

--check says whether the tree ALREADY carries the change.

    python3 dev/patch-1110.py
    python3 dev/patch-1110.py --check
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

APPS = "app/src/main/java/com/myhub/app/Apps.kt"
MANIFEST = "app/src/main/AndroidManifest.xml"
PAGE = "app/src/main/assets/index.html"
GRADLE = "app/build.gradle.kts"
NOTES = "PATCH_NOTES.md"
README = "README.md"
STORE = "PLAY_STORE.md"

V = "1.11.0"
OLD = "1.10.7"

ANCHOR = "        // The two slots. A slot is not built for anything: it carries no package names and no"

CARD = """        HubApp(
            id = "usft",
            title = "USFT",
            // USFT is built out of its own repository, and its applicationId has been com.usft.app
            // from the first commit - the same id its release APK is signed under. The name is the
            // fallback, for a phone that carries the APK under an id this card does not know.
            packages = listOf("com.usft.app"),
            aliases = listOf("USFT")
        ),
"""

MANIFEST_COMMENT_OLD = r"""      FamTM is com.FamTM.app: it was com.familytree.app until that turned out to be another
      listing's id, and a package name is only ever one app's.
"""

MANIFEST_COMMENT_NEW = MANIFEST_COMMENT_OLD + r"""
      USFT is com.usft.app, the id its release APK is signed under.
"""

PACKAGE_OLD = '        <package android:name="app.unote" />\n'
PACKAGE_NEW = PACKAGE_OLD + '        <package android:name="com.usft.app" />\n'

OTHERS_OLD = """  { label: 'UNote', sub: 'Notes that link themselves, behind a PIN',
    url: 'https://anekthegreat.github.io/UNote/' }
];"""

OTHERS_NEW = """  { label: 'UNote', sub: 'Notes that link themselves, behind a PIN',
    url: 'https://anekthegreat.github.io/UNote/' },
  { label: 'USFT', sub: 'Spreadsheets, read the way Excel wrote them',
    url: 'https://github.com/AnekTheGreat/USFT/releases/latest' }
];"""

NOTE_OLD = r"""    note: 'The five apps beside this one, in the same order every app in the family lists them.\n\n' +
      'SideCut opens its Play listing. FamTM, MeasureT, UJournal and UNote open the page or the\n' +
      'release they install from, in the phone\'s own browser: one tap, and never a package that\n' +
      'installs itself.',"""

NOTE_NEW = r"""    note: 'The six apps beside this one, in the same order every app in the family lists them.\n\n' +
      'SideCut opens its Play listing. FamTM, MeasureT, UJournal, UNote and USFT open the page or\n' +
      'the release they install from, in the phone\'s own browser: one tap, and never a package\n' +
      'that installs itself.',"""

ABOUT_COUNT_OLD = "'The five cards the hub was built with look for their apps by package name"
ABOUT_COUNT_NEW = "'The six cards the hub was built with look for their apps by package name"

ABOUT_PKG_OLD = r"'UJournal installs from the Journal repository as app.ujournal; UNote installs from its own repository as app.unote.\n\n' +"
ABOUT_PKG_NEW = r"'UJournal installs from the Journal repository as app.ujournal; UNote installs from its own repository as app.unote; USFT installs from the USFT repository as com.usft.app.\n\n' +"

README_CARD_OLD = "| **UNote** | the UNote APK |\n"
README_CARD_NEW = README_CARD_OLD + "| **USFT** | the USFT APK |\n"

README_PKG_OLD = '| UNote | `app.unote` | looks for an app named "UNote" |\n'
README_PKG_NEW = README_PKG_OLD + '| USFT | `com.usft.app` | looks for an app named "USFT" |\n'

README_PROSE_OLD = "and UNote from its own repository as `app.unote`."
README_PROSE_NEW = README_PROSE_OLD + " USFT installs from the USFT repository as `com.usft.app`."

STORE_HEAD_OLD = "FIVE CARDS AND TWO SLOTS"
STORE_HEAD_NEW = "SIX CARDS AND TWO SLOTS"

STORE_APPS_OLD = "MeasureT, UJournal and UNote — and two empty slots"
STORE_APPS_NEW = "MeasureT, UJournal, UNote and USFT — and two empty slots"

NOTES_ENTRY = """## 1.11.0 - 6 December 2026

USFT is one of the hub's own apps.

- **A sixth card.** The screen carried five cards, and USFT had none: a phone with USFT installed
  had nothing to tap that opened it. There is a USFT card now, and the screen counts it.
- **It finds the app the APK is signed under.** The card looks for `com.usft.app`, and falls back
  to the name the phone shows it by, USFT.
- **It is on the shelf too.** Other apps lists it beside the rest, opening the release it
  installs from.
- **The explanation matches.** How the hub finds your apps says six cards, and names USFT's
  package beside the others.

"""


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    with io.open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="") as f:
        f.write(text)


def patch(text, old, new, what, touched):
    if new in text:
        return text
    if old not in text:
        sys.exit("%s: neither the old text nor the new is there" % what)
    touched.append(what)
    return text.replace(old, new, 1)


def main():
    check = "--check" in sys.argv
    apps = read(APPS)
    manifest = read(MANIFEST)
    page = read(PAGE)
    gradle = read(GRADLE)
    notes = read(NOTES)
    readme = read(README)
    store = read(STORE)
    touched = []

    if 'id = "usft"' not in apps:
        if ANCHOR not in apps:
            sys.exit("Apps.kt has neither the USFT card nor the place it goes")
        apps = apps.replace(ANCHOR, CARD + ANCHOR, 1)
        touched.append("the USFT card")

    manifest = patch(manifest, MANIFEST_COMMENT_OLD, MANIFEST_COMMENT_NEW,
                     "the manifest's note about USFT", touched)
    manifest = patch(manifest, PACKAGE_OLD, PACKAGE_NEW,
                     "com.usft.app in the queries block", touched)

    page = patch(page, OTHERS_OLD, OTHERS_NEW, "the USFT row on the shelf", touched)
    page = patch(page, NOTE_OLD, NOTE_NEW, "the note under the shelf", touched)
    page = patch(page, ABOUT_COUNT_OLD, ABOUT_COUNT_NEW, "the line that counts the cards", touched)
    page = patch(page, ABOUT_PKG_OLD, ABOUT_PKG_NEW, "USFT's package in the explanation", touched)
    page = patch(page, 'var HUB_PAGE = "%s";' % OLD, 'var HUB_PAGE = "%s";' % V,
                 "HUB_PAGE", touched)

    gradle = patch(gradle, 'versionName = "%s"' % OLD, 'versionName = "%s"' % V,
                   "versionName", touched)

    readme = patch(readme, README_CARD_OLD, README_CARD_NEW, "the README's card table", touched)
    readme = patch(readme, README_PKG_OLD, README_PKG_NEW, "the README's package table", touched)
    readme = patch(readme, README_PROSE_OLD, README_PROSE_NEW,
                   "the README's sentence about packages", touched)
    readme = patch(readme, "on a phone that had all five apps on it",
                   "on a phone that had all six apps on it", "the README's count", touched)

    store = patch(store, STORE_HEAD_OLD, STORE_HEAD_NEW, "the Play description's heading", touched)
    store = patch(store, STORE_APPS_OLD, STORE_APPS_NEW,
                  "the Play description's list of apps", touched)

    if "## %s " % V not in notes:
        notes = NOTES_ENTRY + notes
        touched.append("PATCH_NOTES")

    probes = [
        ('id = "usft"' in apps, "Apps.kt has no USFT card"),
        ('packages = listOf("com.usft.app")' in apps, "the card does not look for com.usft.app"),
        ('aliases = listOf("USFT")' in apps, "the card has no name to fall back on"),
        (apps.count("\n        HubApp(") == 8, "the card list is not six apps and two slots"),
        ('<package android:name="com.usft.app" />' in manifest, "the manifest does not name USFT"),
        ("{ label: 'USFT'" in page, "the shelf has no USFT row"),
        ("github.com/AnekTheGreat/USFT/releases/latest" in page, "the shelf row points elsewhere"),
        ("The six apps beside this one" in page, "the shelf still says five apps"),
        (ABOUT_COUNT_NEW in page, "the explanation still says five cards"),
        ("com.usft.app" in page, "the explanation does not name USFT's package"),
        ('var HUB_PAGE = "%s";' % V in page, "the page does not say %s" % V),
        ('var HUB_PAGE = "%s";' % OLD not in page, "the page still says %s" % OLD),
        ('versionName = "%s"' % V in gradle, "build.gradle.kts does not say %s" % V),
        ("## %s " % V in notes, "PATCH_NOTES has no %s entry" % V),
        ("| **USFT** | the USFT APK |" in readme, "the README has no USFT card"),
        ("| USFT | `com.usft.app` |" in readme, "the README has no USFT package row"),
        (STORE_HEAD_NEW in store, "the Play description still says five cards"),
        (STORE_APPS_NEW in store, "the Play description does not list USFT"),
        ("myhub-page" in page, "the page lost its myhub-page marker"),
    ]
    bad = [why for ok, why in probes if not ok]
    if bad:
        sys.exit("; ".join(bad))

    if check:
        if touched:
            sys.exit("the tree does not carry %s yet (%s)" % (V, ", ".join(touched)))
        print("all %d checks pass - the tree carries My Hub %s" % (len(probes), V))
        return

    write(APPS, apps)
    write(MANIFEST, manifest)
    write(PAGE, page)
    write(GRADLE, gradle)
    write(NOTES, notes)
    write(README, readme)
    write(STORE, store)
    print("My Hub %s written: Apps.kt, the manifest, the page, build.gradle.kts, PATCH_NOTES.md, "
          "README.md and PLAY_STORE.md" % V)


if __name__ == "__main__":
    main()
