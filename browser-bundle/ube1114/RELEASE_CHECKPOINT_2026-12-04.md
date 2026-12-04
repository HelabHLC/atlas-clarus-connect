# ATLAS Clarus Startup Edition — Public Beta checkpoint

Date: 2026-12-04 (Europe/Berlin).
Release: UBE11.14 Public Beta Adapter v0.1.1.
Public URL: https://arbe-lambda-star.com/atlas-clarus-browser-bundle/

## Evidence
- WordPress option `atlas_ube1114_public_live` returned `1` after activation.
- User screenshot shows Startup Edition in the regular Browser Bundle navigation without preview parameter.
- Earlier incognito screenshot shows the tab in preview mode without login.
- Private RC v0.1.2 direct ACMS Research Card transfer was observed in the browser; subsequent PDF preserves displayed target Lab and SID6.
- Public preview test PDF supplied by user records target Lab 88.4 / -13.35 / 78.18, predicted Lab 88.2751 / -13.4531 / 78.4687, predicted CIEDE2000 0.107186, Epson ET-8550 Premium Glossy Photo Paper High, relative colorimetric, BPC off. SID6: `0.0877_0.6997_0.8635_0.6943|562.9421|603.5363`. Recorded ICC SHA-256: `48ba2247dd13d53820e3698c4dd0a65ad0918b66615c446e8b30ad8ad5d464bf`. Recorded spectral SHA-256: `508ec1ea0972303ab040a8e349bd4bc4af189aa0e5d9f650a811deb902790e00`.
- Earlier browser proof cards record predicted Delta E00 1.047579 (Photo Paper Glossy) and 0.020111 (Velvet Fine Art), for different targets.
- Private endpoint denied incognito access with Forbidden; numeric HTTP status was not independently observed.

## Release boundaries
BYOS: user-supplied ICC profiles, no redistribution of third-party profiles intended. ACMS formulations are model predictions, not dosing instructions. Personal Proof Card is unmeasured, not a certified contract proof or production approval. Matching printer, ink, media, driver settings and preservation of device values are required. No physical print validation. PDF metadata alone cannot independently verify spectral hash without original 36 samples or establish browser login status. Final anonymous control on normal URL without preview parameter remains open. License review remains open. No new functions or industrial process control in scope.

## Rollback
Separate adapter can be disabled via its WordPress administration screen or deactivated; existing UBE03 runtime retained by design. Stored UBE03 runtime manifest SHA-256 before release: `5053ab4d458f39edb2789566d507115a128f3dd680e04155a03d15a847609984`. Live rollback not performed.

This checkpoint documents evidence, not a complete source-code or binary archive. No production branch merge.
