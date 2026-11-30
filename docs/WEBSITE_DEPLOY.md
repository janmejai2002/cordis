# Website deployment (cordis.janmejai.in)

The public marketing site is the static folder `web/`. GitHub Pages serves a staged
allowlist of it at **https://cordis.janmejai.in** from `janmejai2002/cordis@main`.

## Pieces

| Thing | Where |
|---|---|
| Site source | `web/` (`index.html`, `app.js`, `styles.css`, `assets/3d/*.png`) |
| Deploy workflow | `.github/workflows/pages.yml` (`push` on `web/**` + manual dispatch) |
| Publish allowlist | the `Stage public site files` step: `index.html`, `app.js`, `styles.css`, `robots.txt`, `sitemap.xml`, `CNAME`, `assets/` |
| Custom domain | `web/CNAME` = `cordis.janmejai.in`, also pinned in the repo's Pages settings |
| Tests | `node --test web/app.test.js` (10 tests: rendering helpers, SEO tags, JSON-LD, allowlist) |

Everything else in `web/` (`DESIGN_NOTES.md`, `GTM_COPY_AND_FUNNEL_SPEC.md`, `app.test.js`,
`scripts/render_3d_assets.py`) stays in the repo but is **not published** — verified 404 in
production.

## DNS (Spaceship → janmejai.in)

| Type | Name | Value |
|---|---|---|
| CNAME | `cordis` | `janmejai2002.github.io` |
| CNAME | `www` | `janmejai2002.github.io` (user site) |
| A | `@` | `185.199.108.153`, `.109.153`, `.110.153`, `.111.153` (user site) |
| TXT | `_github-pages-challenge-janmejai2002` | domain-verification token |

TLS is issued automatically by GitHub Pages and HTTPS enforcement is on; no cert to renew.

## Operations

```powershell
# deploy current main without changing content
gh workflow run pages.yml --ref main
# check the last deploy
gh run list --workflow pages.yml --limit 3
# site/cert state
gh api repos/janmejai2002/cordis/pages
```

Rollback = revert the offending commit on `main` and let the workflow redeploy.

## SEO contract (kept in sync by tests)

`web/index.html` head owns canonical `https://cordis.janmejai.in/`, Open Graph + Twitter
cards, and one JSON-LD `@graph` (Organization, SoftwareApplication with the page's real
`$0` / `$24` offers, FAQPage mirrored from the on-page FAQ). `web/robots.txt` points at
`https://cordis.janmejai.in/sitemap.xml`. If the domain ever changes, the tests fail until
every absolute URL moves with it.

## Parked follow-ups for the Cordis work itself

- The CI workflow `cordis.yml` is green on Linux 3.11/3.12/3.13 (373 tests) after the
  POSIX path-normalization fix in `cordis/hooks.py`.
- Google Search Console: the apex domain has a verification TXT; add a `cordis.janmejai.in`
  property (or use the domain property) and submit `sitemap.xml`.
- `og:image` is `assets/3d/hero-vault.png` (1440x960, 1.9 MB). A dedicated 1200x630 card
  would make link previews faster.
