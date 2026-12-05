# UBE11.14-CI03 — private browser acceptance

Test the exact CI02 browser candidate by its pinned archive SHA-256. Build and
extract only in CI temporary storage, then launch actual Chromium at a file URL
in desktop and mobile-sized viewports. Test the link and version, local HLC
selection, master metadata, palette persistence and a real clicked popup with
an intercepted target, confirming GET/no body/no referrer/no opener. Observe
external requests and page errors. In a separate fresh context, make a read-only
click to the actual configured endpoint; log HTTP status/redirect and title.
A 2xx is reachability, not verified ACMS functionality. If live reachability is
blocked or fails, local browser results remain valid but live acceptance is open.

No user image, profile, colour or recipe is sent; no actual user test file is
included. No WordPress installer is built. No full visual human acceptance,
physical proof, legal acceptance or public deployment is implied. CI artifacts
contain evidence only, not the package or screenshots. Original RC28, CI02
builder, pins and production branches remain unchanged.
