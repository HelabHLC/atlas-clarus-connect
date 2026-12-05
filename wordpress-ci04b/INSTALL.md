# ATLAS Clarus CI04B Yamato — 0.1.1-beta1

Separate test plugin for the existing https://arbe-lambda-star.com/yamato page.
No page edits, public route, production option or automatic runtime switch.
Only an administrator with a valid nonce can load the preview via admin-post.
A toolbar link appears on Yamato for an authorized administrator; a separate
Tools menu is available. The existing page and original CI04 remain unchanged.

Three known palette storage keys (including legacy migration reads) are
namespaced in the delivered preview after verification of the unchanged CI02
archive. This prevents accidental mixing with the existing palette storage.
Same-origin storage is NOT a security boundary: use synthetic test data only.
No confidential palette, image, ICC profile or recipe is authorized for testing.
Actual host cache, permissions, anonymous access and rollback must be verified
before further use. No ZIP is uploaded to public GitHub artifacts.

Build commands from this branch:
  python browser-bundle/ube11-ci02/build_candidate.py --output-dir /tmp/ci04b-bundle
  python wordpress-ci04b/build_private.py --bundle /tmp/ci04b-bundle/ATLAS_Clarus_Browser_Bundle_v0.2.1-rc1-acms-navigation.zip --output-dir /tmp/ci04b-plugin

Install only after approval and verified private transfer. Deactivate/remove
this distinct plugin to withdraw preview access; its browser test keys remain
until explicitly cleared. Do not clear the production palette keys.
