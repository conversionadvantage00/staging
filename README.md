# Staging

Every branch in this repo (except `main`) is published as its own staging site:

`https://<username>.github.io/staging/<branch-name>/`

The index of all sites is at `https://<username>.github.io/staging/`.
Search engines are blocked (robots.txt + noindex), but anyone with a link can open a site.

## Add a new staging site (GitHub Desktop)
1. Current branch → **New branch**, name it (e.g. `500SE-promo`), based on `main`.
2. Copy the site's files into the repo folder (`index.html` at the top level). Keep the `.github` folder.
3. Commit, then **Publish branch**.
4. Wait about a minute (check the Actions tab), then open the URL above.

Deleting a branch removes its site on the next run.
