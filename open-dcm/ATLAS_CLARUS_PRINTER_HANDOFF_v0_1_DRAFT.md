# ATLAS Clarus printer handoff — record draft v0.1

**Status:** design draft, private development branch  
**Scope:** define the color request Clarus can pass onward; no printer/RIP connection or color conversion is implemented here.

## Record contents

One request carries:

1. **ATLAS Clarus reference address** — the six-value SID4 + ARBE address is the primary identifier. Keep its exact stored form; do not derive or round it again during handoff.
2. **Customer RGB input** — original 8-bit RGB triplet plus the complete source-space decision object. Preserve whether the source space was user-confirmed or assumed, and any recorded source ICC SHA-256.
3. **Colorimetric target** — Lab triplet with illuminant, observer and basis stated explicitly. This prevents an unqualified Lab number from being treated as a complete target.
4. **Optional provenance** — original HLC identifier as a cross-reference, and the full reflectance curve with its wavelength grid when available.

Proposed shape:

```json
{
  "schemaVersion": "0.1.0-draft",
  "reference": {
    "system": "ATLAS Clarus",
    "address6": "<stored SID4 + ARBE address>",
    "sourceHlcAddress": null
  },
  "customerInput": {
    "rgb8": [0, 0, 0],
    "sourceDecision": {
      "source_space": "srgb",
      "source_space_label": "sRGB IEC61966-2.1",
      "source_space_status": "ASSUMED_SRGB_UNVERIFIED",
      "user_confirmed": false,
      "source_icc_sha256": null,
      "icc_space_conflict": false,
      "conversion_status": "NOT_PERFORMED",
      "warranty": "NO_SOURCE_COLOUR_ACCURACY_WARRANTY"
    }
  },
  "target": {
    "lab": [0.0, 0.0, 0.0],
    "illuminant": "D50",
    "observer": "2deg",
    "basis": "<for example: stored nominal HLC target or spectral recalculation>"
  },
  "spectrum": null
}
```

The numeric values above are placeholders, not a color example.

## Boundary

This record separates the customer's original digital input from the Clarus reference and its Lab target. It is not itself a printer command. Selecting an output ICC profile, calculating device values, choosing a RIP/export format and checking a physical print are later steps.

The HLC identifier remains optional provenance; it is not the primary ATLAS Clarus identity.