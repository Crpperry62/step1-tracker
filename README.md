# Step 1 study tracker

A web app version of my USMLE Step 1 study tracker: Sketchy Micro, Sketchy Pharm, Pathoma, Bootcamp and First Aid checklists with AnKing v12 card counts, UWorld and AMBOSS block logs, a day-by-day plan to the Apr 3, 2027 exam, practice tests, weak areas and charts.

It's a static site (plain HTML and JavaScript, no build step), hosted on GitHub Pages. Progress syncs across devices through Supabase. Without Supabase it still works and saves in the browser.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app |
| `data.json` | Video lists, card counts, First Aid sections, the daily plan and practice tests, extracted from `Step 1 Study Tracker.xlsx` |
| `config.js` | Your Supabase URL and publishable key |
| `supabase/schema.sql` | The database table and its privacy rules |
| `vendor/supabase.js` | supabase-js 2.119.2 (MIT), bundled so the app needs no CDN |
| `manifest.webmanifest`, `icons/`, `sw.js` | Home-screen app name, icon and install support (the service worker caches nothing) |
| `tools/anki_progress.py` | Builds an Anki progress import file from exported card data (read-only) |
| `tools/extract.py` | Rebuilds `data.json` from the spreadsheet |

## Set up sync (about 10 minutes, once)

1. Make a free account at supabase.com and create a new project (any name and region; save the database password somewhere).
2. In the project, open **SQL Editor**, paste all of `supabase/schema.sql`, and click **Run**.
3. Open **Authentication > URL Configuration**. Set **Site URL** to your GitHub Pages address, e.g. `https://YOUR-USERNAME.github.io/step1-tracker/`, and add the same address under **Redirect URLs**.
4. Open **Project Settings > API** (or the **Connect** button) and copy the **Project URL** and the **publishable** key (older projects call it the `anon` `public` key). Never use the `service_role` / secret key here.
5. Put both into `config.js` and commit.
6. Open the site, go to **Today > Account & sync**, enter your email, and click the link Supabase emails you. Do this on each device.
7. For signing in from the home-screen app: open **Authentication > Emails > Templates > Magic Link** and add a line such as `<p>Or enter this code: {{ .Token }}</p>` to the message, then Save. On iPhone the home-screen app keeps its own sign-in separate from Safari, so there you type the code instead of tapping the link.
8. Optional, after you've signed in once: in **Authentication > Sign In / Providers**, turn off **Allow new users to sign up** so nobody else can make an account on your project.

Free Supabase projects pause after a week with no activity; opening the dashboard and clicking **Restore** wakes them up, and no data is lost.

## Sync from Anki (Mac, Chrome)

The **Sync from Anki** button (Today and Topic mastery tabs) reads your AnKing deck through the AnkiConnect add-on and saves the results to your account, so your phone sees them too. It only uses read-only AnkiConnect actions (`requestPermission`, `findCards`, `multi`) and never changes, suspends or unsuspends anything.

What it reads:
- Cards seen in each First Aid chapter: `"tag:#AK_Step1_v12::#FirstAid::<chapter>" -is:new`, out of all cards with that tag.
- For each video you've ticked done: total cards, and cards that aren't suspended (`-is:suspended`). These counts drive the "still suspended" flags.

Setup (once):
1. In Anki: **Tools > Add-ons > Get Add-ons**, enter code `2055492159` (AnkiConnect), then restart Anki.
2. **Tools > Add-ons >** select AnkiConnect **> Config**. Change `webCorsOriginList` to `["http://localhost", "https://crpperry62.github.io"]`, click Save, and restart Anki.
3. With Anki open, open the site in **Chrome** on the same Mac and press **Sync from Anki**. If Chrome asks to allow access to devices on your local network, click Allow. If Anki shows a popup asking whether to allow this site, click Yes.

Safari and phones can't reach Anki on your Mac, so sync on the Mac. The copy hosted on claude.ai can't sync either, because its pages aren't allowed to call other addresses. There, use the import file or type the counts in.

## Anki progress import file (fallback)

`tools/anki_progress.py` turns exported card data (for example, pages saved from the AnkiMCP connector) into `step1-anki-progress.json`, which the site imports with **Import Anki progress file**. The format is `{"format": "step1-anki-progress", "version": 1, "generated": ISO-time, "chapters": {"<FA chapter tag>": {"seen", "total"}}, "videos": {"<video tag>": {"total", "active"}}}`, where tags have no `tag:` prefix. Run `python3 tools/anki_progress.py data.json cards*.json -o step1-anki-progress.json` (use `--inspect` first to check the fields). It's read-only.

## Add it to your phone's home screen

- **iPhone (Safari):** open the site, tap **Share**, then **Add to Home Screen**. Open the new Step 1 icon, go to Today > Account & sync, and sign in with the emailed code.
- **Android (Chrome):** open the site, tap the **⋮** menu, then **Add to Home screen** or **Install app**.

The icon and app colours live in `icons/` and `manifest.webmanifest`.

## Turn on GitHub Pages

Repo **Settings > Pages > Build and deployment**: Source **Deploy from a branch**, branch **main**, folder **/ (root)**, then Save. The site appears at `https://YOUR-USERNAME.github.io/step1-tracker/` within a minute or two.

## Notes

- Anki cards are only ever **flagged**. The app never touches your deck: finished videos whose cards weren't all active on Nov 30, 2026 show up under Today > Anki with a search to paste into Anki's Browse window.
- Video ids are the spreadsheet's row numbers. If you rebuild `data.json`, keep the rows in the same order, or saved ticks will land on the wrong videos.
- Rebuild `data.json`: `python3 tools/extract.py "Step 1 Study Tracker.xlsx" data.json` (needs `openpyxl`).
