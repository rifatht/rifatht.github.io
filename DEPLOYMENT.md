# Deployment

## 1. Preview on Windows
Extract the entire public ZIP into a normal folder. Double-click `START_LOCAL.bat`. The launcher checks Python 3.10+, offers installation through WinGet if needed, validates the files, and starts an HTTP server bound to 127.0.0.1. No pip packages are needed for the website. It opens the academic homepage; the terminal displays the exact URL (normally http://127.0.0.1:8000/). Keep the window open; Ctrl+C stops the server. Restart after editing files.

Open **Software → Map Studio**. Select an embedded shapefile or upload your own. A standalone map (`MAP_STUDIO_OFFLINE.html`) also runs directly in Chrome/Edge. The other apps are best opened through the server.

## 2. First GitHub deployment
1. Sign in to GitHub and open `https://github.com/rifatht/rifatht.github.io`. Back up the existing repository (tag or separate branch). Clone the existing repo with GitHub Desktop or Git for Windows.
2. Copy the **contents** of the public ZIP into the clone root. Replace matching files, preserving `.git`, domain configuration and intentional public content. Include hidden `.github/`, `.nojekyll`, `public-files.json` and `tools/`. Never commit the private kit, database, backups or correspondence.
3. On GitHub, Settings → Pages → Build and deployment → Source: **GitHub Actions**. Check Actions are enabled; keep one Pages deployment workflow.
4. Commit and push to the actual default branch through GitHub Desktop. Alternatively run `DEPLOY_TO_GITHUB.bat` in the clone. It verifies the repository, checks the allowlist and stages only release files after you type `DEPLOY`; review the diff, then type `PUSH`. Git must be installed and authenticated. It never force-pushes or deletes remote files automatically.
5. In Actions, open **Validate and publish academic website**. Verify the build and deploy jobs succeed. Approve the `github-pages` environment if requested. Open the URL shown under Settings → Pages.

The workflow runs computational tests, checks local references and stages only the public allowlist before publishing. Once set up, future pushes to the default branch trigger deployment automatically.

## 3. Check the live release
- Homepage and research/software links, including `https://rifatht.github.io/lab/`.
- Map Studio: click a country; load a Dhaka demo; import a shapefile/KML; draw and measure.
- Each analytical workspace: load the demo, change parameters, import a compatible file.
- TerraSense: offline GeoTIFF demo, local TIFF upload, and a live satellite search (external services may fail).
- Mobile display, street tiles, accessibility and signed-out checks that retired PDF URLs return 404.

## 4. Troubleshooting
| Problem | Action |
|---|---|
| Python missing | Approve WinGet installation or install Python from python.org. Reopen launcher. |
| Port occupied | Use the URL printed by the launcher. |
| Controls not responding | Extract the entire archive; open through the launcher rather than ZIP viewer; refresh Ctrl+F5. See on-screen error. |
| Map tiles unavailable | Use offline Natural Earth boundaries. |
| Shapefile misplaced | Include PRJ; convert unsupported CRS to EPSG:4326 in GIS software. |
| GitHub push fails | Check authentication, origin and default branch; reconcile remote changes. |
| Pages build fails | Inspect Actions logs; confirm Pages source and permissions. |

## 5. Maintain or roll back
Run `python tools/site_tools.py check` for local references and embedded data. Node 22 is needed only for tests: `node lab/map/tests.cjs`, `node lab/terrasense/tests.cjs`, `node lab/terrasense/formula-tests.cjs`. Stage with `python tools/site_tools.py stage _site` into an empty folder. Edit `public-files.json` when intentionally adding or removing public files. `release-sha256.json` records packaged file hashes.

To roll back, revert the release commit and push normally. Do not restore retired personal PDF URLs. A rollback to an older version can expose them again. Old files left in your clone are not published by the allowlisted workflow, but committed files are still accessible in the public repository; review and remove obsolete public files deliberately.

No Windows executable or server is required on GitHub. Satellite access and map tiles depend on external services.

## 6. Required privacy cleanup when replacing an older release
The following formerly published paths must be removed from the existing repository working tree before committing with GitHub Desktop (or via explicit `git rm` for tracked paths). A ZIP overlay does not delete files. The Pages allowlist excludes them, but a public repository can still expose tracked copies.

- `assets/Rifat_Hossain_Talukder_Application_CV.pdf`
- `assets/Rifat_Hossain_Talukder_CV.pdf`
- `assets/Rifat_Hossain_Talukder_Thesis.pdf`
- `assets/Rifat_Hossain_Talukder_Selected_Academic_Works.pdf`
- `assets/Rifat_Hossain_Talukder_Research_Portfolio.pdf`
- `assets/Rifat_Hossain_Talukder_Research_Brief.pdf`
- `assets/Trip_Reduction_Poster.pdf`
- `assets/Rifat_Hossain_Talukder_Selected_Academic_Works_Compact.pdf`
- `assets/img/trip-reduction-poster.webp`

Also verify no other personal documents are tracked. Do not publish the private kit. Old commits, forks, caches or previously downloaded copies may still contain the files; deleting current files does not erase history. If they were published before, review repository history and GitHub sensitive-data removal guidance before undertaking a history rewrite. Do not restore old releases without reapplying these privacy changes.

## 4.2.1 retirement cleanup
The six retired app folders and obsolete supporting files are not part of this release. Copying new files over the old repository does not remove old files. Review `RETIRED_WEBSITE_FILES.md` at the private distribution root, delete those exact tracked paths and commit the deletions before deployment. The deploy helper refuses to continue while these old files remain tracked. GitHub Pages stages only the current allowlist. Old URLs will be unavailable after a successful deployment; old repository history remains.
