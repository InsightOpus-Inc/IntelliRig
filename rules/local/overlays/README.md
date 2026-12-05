# This repository's overlays of its own seeds

This repository reads its seeds in place from `seeds/` (see
`rig.config.json`: `"seeds": [{"source": "intellirig", "dev": "seeds"}]`).
When this repository strikes, promotes or retires one of the rules it ships,
it records that here, not in the seed. The seed's text is what every project
receives, and it stays free of this repository's history.

An overlay is a file named for the seed rule it extends. It holds only this
repository's own data:

```
---
extends: intellirig/<slug>@<version>
occurrences:
  - "2026-12-04"
---
```

It may set `occurrences`, `enforcement` (with `decided`), `trigger` and
`relates` (both added to the seed's), and `retired`. Any body text is shown
under "In this project", after the seed's text. `rig compiler --check` refuses
an overlay that sets anything else, or that names a seed rule that is not
there, and a seed file that holds a strike.

This folder is empty while this repository has no judgment of its own on a
rule it ships.
