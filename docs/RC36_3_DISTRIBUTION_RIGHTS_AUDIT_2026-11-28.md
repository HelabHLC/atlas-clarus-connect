# RC36.3 — distribution rights review, 2026-11-28

**Decision: HOLD public package; isolated owner staging remains accepted.** This is a technical/provenance review, not a binding legal opinion. Do not treat BYOS or an earlier public release as evidence of redistribution rights.

## Exact artifact inspected locally

- Installer SHA-256: `4197c94d14204b74f0e9ed8af7fca8d322f57c2d95c42bf66291f098eb5e6c0e`.
- Guarded ZIP payload SHA-256: `5f4ab6dbd293d9fb0070fbd58b6f4c72acae28fc83e208d0fb1b2d0959559f56`.
- Matches [CI run 46171721571](https://github.com/HelabHLC/atlas-clarus-connect/actions/runs/46171721571). 342 hashed runtime assets plus checksum list. No raw private extension files, empty ICC profile bank, 59 catalogue profiles with public_bundle_allowed=false. Prior scanner found no identifiable ICC profile bytes; not a legal clearance.
- Official freieFarbe XL source archive SHA-256 `49d0bc10aeb90ee4b6f30d20305dd919caa37eca94e81a80ebf8e23b36ed1bdd` matches [official download page](https://freiefarbe.de/thema-farbe/software/). Parsed original CxF and shipped atlas-data.js: 13,283 distinct addresses on each side, exact set equality. Independently computed nominal CIELAB from HLC addresses: maximum component error 0.0000620683362. This does not establish that the CxF contains the stored Lab values (it contains spectra), nor provenance of all stored RGB values or independent spectral colorimetry.

## Rights matrix

| Payload | Status and required action |
|---|---|
| Original HLC database | [freieFarbe licence](https://freiefarbe.de/licence/) expressly permits database reuse/modification under zlib; keep attribution, modified-data notice, full licence. PDF/other CC BY-ND material is separate. Address/nominal Lab check passed. Stored RGB provenance/reproduction still needs documented comparison. Do not silently change frozen master. |
| Original code and naming layer | Repository GPL-2.0-or-later / CC BY 4.0 map; designer payload explicitly declares ATLAS-only public projection. Include full applicable licence texts and exact corresponding source/build instructions in release; current runtime has licensing summary and LCMS notices but not the full root GPL/zlib texts. |
| GamutMap process views | Shipped atlas-data.js includes 77 source-declared gamut views. docs/process-libraries includes 163 gzip source files, including captured AJAX HTML tables, and derived membership/catalogue JSON. [GamutMap legal page](https://www.gamutmap.de/site/content/legal) describes CC BY-ND for atlas files but does not expressly authorize republication of its complete captured response tables or modified database. [Imprint](https://www.gamutmap.de/site/content/imprint). Obtain specific permission or omit captured responses and uncleared derived memberships from all embedded/external copies, including dependent UI. |
| Historical observed coverage | 16 views embedded in atlas-data.js, e.g. Solid Coated, SkinTone, textile proxies. Repository LICENSING.md states source authority unresolved. No Pantone identity claimed, but that is not a provenance clearance. Exclude unless independently cleared. |
| Basis-23 | Derived recipes only, CHSOS permission recorded in issue #24, original correspondence not rechecked; [PaintMixing README](https://github.com/miciwan/PaintMixing#license-and-image-credits) explicitly grants CC BY 4.0 for data. Verify CHSOS permission scope, complete author/source/licence/change attribution. |
| ACMS recipe candidates | assets/acms-data.js references CHSOS, Kimera, GOLDEN and manufacturer lanes; source hashes do not establish redistribution terms. Hold pending source-specific evidence, or remove consistently from reduced distribution. |
| ICC | No third-party output ICC bytes detected; maintain local import, catalogue factual metadata only, no byte-identity claim for GamutMap calculations. Catalogue metadata/derived library memberships are separate from binary rights. |
| LittleCMS / lcms-wasm | MIT notices and provenance present in docs; keep notices and verify final compiled assets against declared upstream. |
| Private extension | 6,832 synthetic records plus private master/index not bundled. Only exact locally supplied files accepted. No public extension download or physical print approval. Public default remains 13,283 original references. |
| Research BYOS | Standalone code and documentation identify user-supplied data; no rights transfer from users. Preserve source links and notices. |

## Next release gate

Resolve provenance for existing RGB values, GamutMap and observed views, and recipe products. For reduced public distribution, remove uncleared payloads from **both external and inline copies**, including legacy libraries and dependent UI, without changing frozen master identity or altering rights notices; include full applicable licenses and matching source. Inventory every resulting file, re-run all affected regression tests, then build separately verified public deployment package and test production rollback. Do not simply flip deployment_allowed or make the administrator-only package public.

No production, master, private files or deployed staging runtime changed by this audit.
