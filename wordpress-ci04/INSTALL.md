# ATLAS Clarus CI04 Private Browser Acceptance — 0.1.0-beta1

Do not install on the public production site. This separate plugin contains the
pinned CI02 archive inside guarded PHP, not publicly served HTML or ZIP files.
It does not extract a runtime into uploads, register rewrite routes, switch any
production options, or publish a shortcode. Only the single self-contained
index is served through a nonce-checked authenticated admin-post action.
No anonymous or non-admin access is intended. A dedicated HTTPS staging origin
is required (separate browser storage from production); the known production
hosts arbe-lambda-star.com and www.arbe-lambda-star.com are explicitly denied.
Only administrators are authorized in this first candidate.

Build from the CI04 checkout:
  python browser-bundle/ube11-ci02/build_candidate.py --output-dir /tmp/ci04-bundle
  python wordpress-ci04/build_private.py --bundle /tmp/ci04-bundle/ATLAS_Clarus_Browser_Bundle_v0.2.1-rc1-acms-navigation.zip --output-dir /tmp/ci04-plugin

On a separate authorized HTTPS staging WordPress installation only, set in
wp-config.php (replace the example with the actual staging origin; no path):
  define('WP_ENVIRONMENT_TYPE', 'staging');
  define('ATLAS_CLARUS_CI04_STAGING_ORIGIN', 'https://staging.example.test');

PHP 7.4+ with ZipArchive is required. Upload the resulting plugin ZIP through
the staging administration and activate. Tools > ATLAS Clarus CI04 provides
the guarded preview. Activation does not switch any existing application.
Use synthetic test data only. Test logged-out access, non-admin access, nonce,
cache behavior and staging isolation on the actual host. Deactivate/remove
this separate plugin to restore the previous plugin state; staging browser
storage created during testing is not automatically removed. No real hosting
acceptance, legal acceptance, full ACMS function test or deployment is claimed.
No installable ZIP is uploaded to the public repository or its Actions artifacts.
