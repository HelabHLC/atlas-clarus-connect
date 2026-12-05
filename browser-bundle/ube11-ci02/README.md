# UBE11.14-CI02 — versioned ACMS navigation

Research candidate: `0.2.1-rc1-acms-navigation`. No release or deployment is authorized.

The original RC28 builder, sources, manifest, archive pins and WordPress/Android
wrappers remain untouched. Build RC28 twice in independent temporary directories,
require its existing SHA-256 and size, then derive two separately named browser
ZIPs. Only index.html (one external link and visible version), BUNDLE_MANIFEST.json
(new version and explicit nondeployment status) and SHA256SUMS.txt may differ.
All other ZIP members, including master and derived data, must be byte-identical.
Both new ZIPs must be byte-identical to one another.

Build: `python browser-bundle/ube11-ci02/build_candidate.py --output-dir /tmp/ube11-ci02`

The new branch CI retains only the JSON evidence; no candidate ZIP is published.
The original nine validation jobs are unchanged. The URL is carried over from
the original ACMS entry proposal; actual online navigation, visual/offline browser
acceptance, legal review and a separately versioned WordPress installer remain
open. No reference or colour data is transmitted by the link itself. This is
navigation, not an ACMS palette/recipe handoff. No physical proof is implied.

Rollback: discard this branch/candidate; no deployment or changes to RC28 are
needed. Do not repin RC28 or merge this candidate before explicit approval.
