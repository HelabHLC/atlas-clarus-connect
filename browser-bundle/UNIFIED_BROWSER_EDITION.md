# Unified Browser Edition — integration stage UBE01
Date: 2026-12-03

One ATLAS. One Reference Library. Powered by ACMS.

## Implemented
- Central WordPress page /atlas-clarus-browser-bundle/ (ID 5344) now contains an ACMS entry section. The stored page content was read back successfully.
- Browser Bundle source adds a separate online ACMS link without changing the existing offline master, A' binding, exports or old recipes.
- Live ACMS runtime header reports RC4-P3 and the activation button for 171,658 references is present. The binary HTTPS download and calculations on IONOS have not been independently tested in this stage.

## Shared-library contract (proposed, not wired)
- Canonical library release: Independent Reference Library RC1. 13,283 original references + 158,375 independently generated computational references. 46,746 new curves are feasibility witnesses, not physically optimised.
- Intended single extended asset: /wp-content/plugins/atlas-clarus-acms-public/runtime/library/ACMS_Open_Reference_RC1.csv.gz.
- Consumers must use the same release manifest and verify compressed and decompressed SHA-256 before activation. No duplicate copies in Browser Bundle. Do not fetch on initial page load.
- Keep the 13,283 master identity namespace, row IDs, palette exports and existing RGB binding intact. Extended records have separate namespace/provenance; never silently replace master IDs. ICC production feasibility is not inferred from catalogue membership.
- Handoff must distinguish fixed spectrum identity from free Lab target D50/2°. Preserve source reference, wavelength grid and provenance; do not silently substitute nominal Lab for a measured spectrum.
- Preserve the historical Basis-23 and legacy ACMS-C/U recipes until explicit migration; the existing acms-recipes.js expects exactly 13,283 master records and cannot be switched to 171,658 by changing a count.
- Sources/licensing: freieFarbe CxF zlib per https://freiefarbe.de/licence/; retain older notice and version-specific uncertainty. CIE licence notices retained. No private research spectra included in this branch.

## Next acceptance gates
1. Fetch the deployed compressed library through real HTTPS, verify hashes, count and activation on IONOS.
2. Build a shared loader adapter with negative controls and legacy master regression tests.
3. Validate selected master reference → ACMS target handoff and Colour Card export without changing identity.
4. Add extended-reference search as an explicitly scoped mode; validate performance, collisions and export/reopen.
5. Build and test Browser Bundle before deployment. No master, main branch, existing production algorithms or recipe data changed by UBE01.
