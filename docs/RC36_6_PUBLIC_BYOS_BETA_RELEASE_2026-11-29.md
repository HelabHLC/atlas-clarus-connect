# ATLAS Clarus RC36.6 — Public BYOS Beta
Release record — 2026-11-29

## Deployment
- Live: https://arbe-lambda-star.com/atlas-clarus-rc36-6-public-byos/
- Product page and user guide (DE/EN): https://arbe-lambda-star.com/atlas-clarus-public-byos-beta/
- WordPress adapter 0.1.0-beta1, independent route and separate admin/public activation options.
- Owner enabled admin preview and confirmed anonymous HTTP 404 before publication. Owner explicitly enabled public access and reported successful anonymous access afterwards. Public option checked via read-only WordPress administration and matches exact runtime digest below.
- Existing RC36.3 remains a separate fallback: https://arbe-lambda-star.com/atlas-clarus-rc36-3-public-byos/
- Main/production branches, master data and previous Browser Edition are not changed by this release record.
- Menu item 5831 now links to the stable RC36.6 product/guide page. Rendered title, link and DE/EN guide verified.

## Exact shipped artifacts (local original ZIP files)
| Filename | Bytes | SHA-256 |
| --- | ---: | --- |
| ATLAS_Clarus_RC36.6_Public_BYOS_Beta_Runtime.zip | 3867656 | eb68f5ecb441dbc489126e117037b07cd24741febc739cceeb92aef9cda85753 |
| ATLAS_Clarus_RC36.6_Public_BYOS_Beta_Installer.zip | 3860241 | 8a9e119352cea6f5bd69e6ec0fd81cf9ff45f059c3c9eb77d1e69c869e7fb407 |
Runtime includes 45 hashed files and SHA256SUMS.txt (list SHA-256 5323353391c18028e0b1d2b031d4796a99105ad26b8276a5f026759449f653f8). Original ZIP fingerprints rechecked locally on 2026-11-29. These files are not yet GitHub Release assets. Do not label a repacked ZIP as the exact original unless its SHA-256 matches. The embedded candidate manifest is intentionally immutable: its pre-publication flags are build-time state, while the actual publication decision is recorded here and in the server options. Do not change the original manifest in place.

## Scope and evidence
- 13,283 public HLC references derived from freieFarbe HLC Colour Atlas XL v1.2 optimized CxF, source SHA-256 b385b04067eeb7883c3178e37c2b4d0c2f03e24216ad425bc239b139efd75eab. Nominal HLC Lab D50, not Lab recalculated from spectra; original 36 reflectances unchanged.
- HLC / SID4 / SID4+ARBE lookup; SID4 at 460, 520, 570, 610 nm and λ*V2 / λ*EE form address6. Uniqueness verified within the respective tested library only.
- Locally imported RGB/CMYK output profiles (prtr), max 48, 16 MiB per file, 192 MiB total. Relative colorimetric, BPC off. Ranking by CIEDE2000 against the unchanged Lab target. Profiles are not bundled or uploaded. Profile description is not verified physical media identity.
- Optional pinned private library import: 20,115 references, including 6,832 synthetic targets (3,237 P3, 3,595 ProPhoto-only); nine SID4 collision groups, no address6 collisions in the tested library. No private reference files shipped or publicly downloadable.
- Local native/WASM regression documented in shipped VALIDATION.json: 153 checks, 115 unique profile/reference pairs, zero device-code and Lab-component differences, maximum ΔE00 difference 1.3322676295501878e-14.
- Owner-assisted IONOS preview: profile import UI and Epson links visible; uploaded H125_L075_C080 comparison JSON records 38/38 completed, 0 failures, all within ΔE00 ≤ 2; best 0.013958975972269829, Exhibition Canvas Natural Gloss, RGB16 37714 / 60299 / 5108. Owner responded with a short affirmative interpreted as confirmation of export provenance; JSON itself does not contain a host identifier. Earlier screenshot showed 36 profiles, so screenshot alone does not establish a 38-profile import. The actual release was explicitly activated by owner and anonymous access confirmed.
- No physical proof or production approval. Mixed RGB/CMYK browser acceptance of the public hosted build and direct manufacturer EXE download remain separate checks. No independent exact upstream WASM rebuild demonstrated.

## Bedienungsanleitung (DE)
1. https://arbe-lambda-star.com/atlas-clarus-rc36-6-public-byos/ öffnen. Im Bereich „Open DCM · Eigene ICC-Profile / Bring your own profiles“ vorhandene Ausgabeprofile verwenden oder die Herstellerlinks nutzen. Epson Commercial/Violet ist ein Beispiel, kein notwendiger Hersteller. Unter Downloads Betriebssystem auswählen, Treiber/ICC beziehen, .icc/.icm entpacken bzw. installierte Profile verwenden (Windows C:/Windows/System32/spool/drivers/color; macOS /Library/ColorSync/Profiles). Keine EXE importieren. Herstellerbedingungen beachten.
2. „Choose Files“: mehrere Profile auswählen. Profilanzahl/Ablehnungen kontrollieren. Für Einzelprofilberechnung Profil im Auswahlfeld wählen.
3. Im öffentlichen HLC-Kern H125_L075_C080 oder SID4+ARBE suchen. Beispiel: 0.0587_0.6376_0.5467_0.2654|469.4960|571.1348. Vorschau ist nicht farbverbindlich.
4. „Open DCM Karte · lokales ICC“ öffnen. „Medienvergleich · Media recommendation (Test)“: Kundentoleranz setzen (Vorgabe 2), Alle/RGB-Drucker/CMYK wählen, „Profile vergleichen“. Rang und Toleranz beachten. Fehler machen die Rangliste unvollständig; kein Toleranztreffer bedeutet kein geeignetes geladenes Profil. „Vergleich JSON“ speichern.
5. Einzelprofil: tatsächlich vorgesehenes Material eingeben, „Calculate locally“, „Calculated JSON“. „Spektrum CSV“ und „Open DCM JSON“ exportieren die Referenz separat.
6. Optional: ausschließlich berechtigte Besitzer des exakt passenden privaten Archivs wählen master_original.json, master_address_index.json und synthetic_reference_library.json im Multi-Gamut Reference Explorer gleichzeitig und klicken „Bibliothek prüfen und laden“. Keine öffentliche Bezugsquelle für die Erweiterung. Synthetische Ziele sind keine gemessenen Druckmuster. Spectral Lab ist eine separate Forschungsanwendung.

## User guide (EN)
1. Launch the live application. Open the local ICC panel. Use your existing RGB/CMYK printer profiles or follow the Epson vendor links. Select the operating system, obtain the appropriate files, extract .icc/.icm profiles or use installed colour profiles (Windows C:/Windows/System32/spool/drivers/color; macOS /Library/ColorSync/Profiles). Never import an EXE. Observe vendor terms.
2. Choose Files, select one or several profiles, inspect count and rejection notices. Select one profile in the dropdown for individual calculation.
3. Search the public HLC core by HLC, SID4 or SID4+ARBE (example above). The screen preview is not a colour proof.
4. Open the local ICC card, set customer tolerance under Media recommendation (default 2), choose all/RGB/CMYK, compare profiles and export comparison JSON. An incomplete ranking cannot establish the global best loaded profile; if none meets tolerance, no suitable loaded profile is identified.
5. For a single profile, enter the intended substrate, Calculate locally, then Calculated JSON. Spectrum CSV and Open DCM JSON export reference information separately.
6. Optional authorised private import only: select the exact three pinned JSON files named above. Synthetic references are research targets. Spectral Lab is experimental.

Licences and provenance: https://freiefarbe.de/licence/; shipped licenses/NOTICE.txt, GPL-2.0-or-later, zlib data, LittleCMS and WASM notices. See live guide for manufacturer links. No ICC binaries or private master extension may be added to public release assets.

Evidence before claims. Usability before complexity.
