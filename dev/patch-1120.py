#!/usr/bin/env python3
"""1.12.0: the page names the cards, so a card no longer needs a new APK.

Run from the repository root. Every edit is anchored on one exact piece of text and stops if it
finds anything else, so a second run fails loudly instead of half-applying.
"""
import sys

def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new in pairs:
        if s.count(old) != 1:
            sys.exit('%s: expected 1 match, found %d for:\n%s' % (path, s.count(old), old[:200]))
        s = s.replace(old, new)
    open(path, 'w', encoding='utf-8').write(s)
    print('edited', path)

edit('app/src/main/java/com/myhub/app/Apps.kt', [
("""    /** Every app this hub carries a card for. */
    val ALL: List<HubApp> = listOf(""",
"""    /**
     * The cards this build was built with, used until the page names its own.
     *
     * The screen ships over the air, so the list that counts is the one the page hands over in
     * [define]; this is the fallback for an older page, and what the hub draws before the page has
     * spoken.
     */
    private val BUILT_IN: List<HubApp> = listOf("""),
("""    const val PREFS = "myhub\"""",
"""    /**
     * The cards on the screen: what the page declared, or [BUILT_IN] when it declared nothing.
     *
     * The page owns the list because the page is the part that updates without an installer. A
     * card added in a page update arrives on the next launch, exactly as a colour or a sentence
     * does; nothing here has to be rebuilt or reinstalled for the hub to carry it.
     *
     * Written from the WebView thread and read from the UI thread, so it is volatile.
     */
    @Volatile
    var ALL: List<HubApp> = BUILT_IN

    /** Replace the card list with the page's. An empty list is refused: the screen would go blank. */
    fun define(cards: List<HubApp>) {
        if (cards.isNotEmpty()) ALL = cards
    }

    fun find(id: String): HubApp? = ALL.firstOrNull { it.id == id }

    const val PREFS = "myhub\""""),
("""        val installed = launchableApps(pm)
        for (alias in e.aliases) {""",
"""        val installed = launchableApps(pm)

        // A package the manifest never named is still reachable when it answers to a launcher
        // intent: the page that names a card is newer than the shell's <queries> list, so the
        // launcher list - which this hub already asks for - is asked which package is that name.
        e.packages.firstOrNull { pkg ->
            installed.any { it.activityInfo?.packageName == pkg }
        }?.let { return it }

        for (alias in e.aliases) {"""),
])

edit('app/src/main/java/com/myhub/app/Bridge.kt', [
(""" * Nothing else is exposed.""",
""" * The page also names its cards ([defineCards]); the shell still decides what a card may reach,
 * which is only ever an app with a launcher icon on this phone.
 *
 * Nothing else is exposed."""),
("""    /** Every app on the phone that has an icon in the launcher, for the picker sheet. */""",
"""    /**
     * The page names the cards it wants drawn; the shell works out which app each one opens.
     *
     * This is what makes the card list part of the screen instead of part of the APK: a page
     * update can add, rename or reorder a card without an installer, and the next launch is
     * already carrying it. Shape is all that is checked here - a unique id, a title, and a handful
     * of package names and aliases - because what a card may reach is unchanged: an app that has a
     * launcher icon on this phone.
     */
    @JavascriptInterface
    fun defineCards(json: String): String {
        val array = try {
            JSONArray(json)
        } catch (e: Exception) {
            return fail("Which cards?")
        }
        val cards = ArrayList<HubApp>()
        val seen = HashSet<String>()
        for (i in 0 until minOf(array.length(), MAX_CARDS)) {
            val o = array.optJSONObject(i) ?: continue
            val id = o.optString("id").trim()
            val title = o.optString("title").trim()
            if (id.isEmpty() || title.isEmpty() || !seen.add(id)) continue
            cards += HubApp(
                id = id,
                title = title,
                packages = strings(o.optJSONArray("packages")),
                aliases = strings(o.optJSONArray("aliases")),
                slot = o.optBoolean("slot")
            )
        }
        if (cards.isEmpty()) return fail("No cards to draw")
        Apps.define(cards)
        return ok(cards.size.toString())
    }

    private fun strings(array: JSONArray?): List<String> {
        if (array == null) return emptyList()
        val out = ArrayList<String>()
        for (i in 0 until minOf(array.length(), MAX_NAMES)) {
            val s = array.optString(i).trim()
            if (s.isNotEmpty()) out += s
        }
        return out
    }

    /** Every app on the phone that has an icon in the launcher, for the picker sheet. */"""),
("""    private fun fail(message: String) =
        JSONObject().put("ok", false).put("message", message).toString()""",
"""    private fun fail(message: String) =
        JSONObject().put("ok", false).put("message", message).toString()

    private companion object {
        /** A page that asks for more than this is broken, not ambitious. */
        const val MAX_CARDS = 24
        const val MAX_NAMES = 8
    }"""),
])

p = 'app/src/main/java/com/myhub/app/Bridge.kt'
s = open(p, encoding='utf-8').read()
old = 'val entry = Apps.ALL.firstOrNull { it.id == id } ?: return fail("No such card")'
if s.count(old) != 2:
    sys.exit('%s: expected 2 card lookups, found %d' % (p, s.count(old)))
open(p, 'w', encoding='utf-8').write(s.replace(old, 'val entry = Apps.find(id) ?: return fail("No such card")'))
print('edited', p, '(lookups)')

edit('app/src/main/assets/index.html', [
('var HUB_PAGE = "1.11.0";', 'var HUB_PAGE = "1.12.0";'),
("""var native = window.Hub || null;""",
"""/* The cards on the screen, named by the page rather than by the shell, so a page update can add or
   change one without an installer. Each card is an id the usage totals are kept under, a title, the
   package names to look for in order, and the names the phone may show the app by. A slot carries
   neither, which is what makes it empty until an app is chosen by hand. */
var CARDS = [
  { id: 'famTM', title: 'FamTM', packages: ['com.FamTM.app'], aliases: ['FamTM', 'Family Tree'] },
  { id: 'sidecut', title: 'SideCut', packages: ['com.SideCut.myapp', 'com.SideCut.play'],
    aliases: ['SideCut Play', 'SideCut'] },
  { id: 'measuret', title: 'MeasureT',
    packages: ['com.CompassEDC.myapp', 'com.measuret.app', 'com.measuret', 'com.measuret.android'],
    aliases: ['MeasureT', 'Measure T', 'Measure', 'Compass EDC', 'CompassEDC'] },
  { id: 'journal', title: 'UJournal', packages: ['app.ujournal'], aliases: ['UJournal', 'Journal'] },
  { id: 'unote', title: 'UNote', packages: ['app.unote'], aliases: ['UNote'] },
  { id: 'usft', title: 'USFT', packages: ['com.usft.app'], aliases: ['USFT'] },
  { id: 'slot1', title: 'Slot 1', packages: [], aliases: [], slot: true },
  { id: 'slot2', title: 'Slot 2', packages: [], aliases: [], slot: true }
];

var native = window.Hub || null;"""),
("""$('#scrim').addEventListener('click', function(e){ if (e.target === this) closeSheet(); });
render();""",
"""$('#scrim').addEventListener('click', function(e){ if (e.target === this) closeSheet(); });
/* The shell draws what this page names. An older shell has no defineCards and answers with the
   cards it was built with, so the screen is the same either way. */
try { if (native && native.defineCards) native.defineCards(JSON.stringify(CARDS)); } catch (e){}
render();"""),
("""'The six cards the hub was built with look for their apps by package name, and if that '""",
"""'The six cards this screen names look for their apps by package name, and if that '"""),
])

edit('app/build.gradle.kts', [
('versionName = "1.11.0"', 'versionName = "1.12.0"'),
])

edit('README.md', [
("""The hub ships knowing which app each card is meant to be, and asks your phone for it:""",
"""The cards are named by the screen, not by the shell — the page that updates over the air carries
the list, and the shell works out which app each card is meant to be. What each card asks your
phone for:"""),
])

notes = open('PATCH_NOTES.md', encoding='utf-8').read()
entry = """## 1.12.0 - 6 December 2026

The cards come from the screen now, the way SideCut's screen carries its own.

- **A card no longer needs a new APK.** The page names the cards it draws, and the shell only
  works out which app each one opens, so adding a card is a page update: it arrives over the air
  on the next launch, like a colour or a sentence.
- **What a card may reach has not changed.** It still opens only an app with a launcher icon on
  this phone, found by the packages the page names, then by name, then by the app you chose by
  hand. The slots, the picker and the usage totals work as before.
- **A package the shell was not built with still resolves.** A card added by a page can name an
  app the manifest's visibility list never heard of; the launcher list the hub already asks for
  answers which package that is.
- **The paper matches.** How a card finds its app says the list lives on the screen.

"""
marker = '## 1.11.0 - 6 December 2026'
if notes.count(marker) != 1:
    sys.exit('PATCH_NOTES.md: expected one 1.11.0 heading, found %d' % notes.count(marker))
open('PATCH_NOTES.md', 'w', encoding='utf-8').write(notes.replace(marker, entry + marker, 1))
print('edited PATCH_NOTES.md')
