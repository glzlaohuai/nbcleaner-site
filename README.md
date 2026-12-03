# NB Cleaner website

Static site for [NB Cleaner](https://nbcleaner.hiimobapps.cn/): landing page, privacy policy and support, in the app's nine languages (English at `/`, the others at `/zh/`, `/zh-hant/`, `/ja/`, `/ko/`, `/de/`, `/fr/`, `/es/`, `/pt-br/`). Served by GitHub Pages from `main`; custom domain via `CNAME`.

The landing page is generated from the App Store listing, so the two cannot drift apart:

```sh
python3 tools/sync.py ../NBPhoneCleaner   # copy the listing (and screenshots) from the app repository
python3 tools/build.py                     # regenerate every page
```

- `tools/listing/` holds the store listing as last synced. Do not edit it here; change it in the app repository's `metadata/` folder.
- `tools/i18n/` holds the privacy policy, the support page and the interface text. Edit these here.
- `tools/build.py` has the settings: set `APP_STORE_URL` once the app is public (until then the button says "coming soon"), and update `UPDATED` when the privacy policy changes.

No analytics, cookies or third-party requests. Everything except English was machine-translated and has not been reviewed by native speakers.
