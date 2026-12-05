# ATLAS Clarus CI04C Yamato Staging — 0.1.2-beta1

Install only in the confirmed WP Staging clone:
https://arbe-lambda-star.com/yamato/wp-admin/

This candidate replaces the erroneous CI04B assumption that Yamato was a
WordPress page. Both home_url and site_url must match the exact Yamato HTTPS
base, admin_url must match the exact Yamato admin-post endpoint, and the
WordPress table prefix must match the observed clone prefix wpstg1_.
The production root and other clones are denied even with administrator login.
No public routes, page edits, database writes, or runtime switch.
The Tools menu is registered only on the confirmed clone. The preview
requires an administrator session and nonce for every request.
CI04B storage namespace is intentionally retained to preserve test palettes.
The unchanged CI02 ZIP is checked before the exact three-key transformation.

Same web origin remains: namespacing is not a security boundary. Synthetic
test data only, no confidential images, profiles, recipes or palettes.
After activation open Tools > ATLAS Clarus CI04C in Yamato administration.
Deactivate/remove CI04B in the production installation separately; do not
alter any production application plugin. No push-to-live.
Deactivate/remove CI04C on the clone for rollback. Browser test keys remain.
Real host checks for access, caching and rollback are still required.
Build on this branch:
  python browser-bundle/ube11-ci02/build_candidate.py --output-dir /tmp/ci04c-bundle
  python wordpress-ci04c/build_private.py --bundle /tmp/ci04c-bundle/ATLAS_Clarus_Browser_Bundle_v0.2.1-rc1-acms-navigation.zip --output-dir /tmp/ci04c-plugin
No installable ZIP in public Actions artifacts.
