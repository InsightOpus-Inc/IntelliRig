---
extends: intellirig/read-back-what-a-tool-wrote@0.16.0
occurrences:
- '2026-11-28'
---

Why this repository holds it: A Windows batch file was written with a redirect to `nul`. The tool that created it changed that to `/dev/null`. On Windows the line failed, printed an error the person had to ask about, and made the script fall back to a different interpreter than the one under test. The first diagnosis blamed the person's machine.
