# Staging

Every branch in this repo (except `main`) is published as its own staging site:

`https://conversionadvantage00.github.io/staging/<branch-name>/`

**The hub** at `https://conversionadvantage00.github.io/staging/` lists every site with search, client and status filters, a grid or list view, and a "recently updated" carousel. It rebuilds on every push.

Search engines are blocked (robots.txt + noindex), but anyone with a link can open a site.

## Add a new staging site (GitHub Desktop)
1. Current branch → **New branch**, based on `main`. The name becomes the URL (e.g. `knysna-500se-promo`).
2. Copy the site's files into the repo folder (`index.html` at the top level). Keep the `.github` folder.
3. Optional: add `staging.json` to label it in the hub:
   ```json
   { "client": "knysna yacht co", "status": "in review", "note": "waiting on hull photos" }
   ```
   Status: `draft`, `in review`, `changes`, `approved`, `live`.
4. Commit, then **Publish branch**. It appears in the hub in about a minute.

## Hub images
The hub uses each site's share image (`<meta property="og:image">`). If a site has none, the workflow takes a screenshot of it automatically.

Deleting a branch removes its site on the next run. The hub's design lives in `.github/staging-index/` on `main`.
