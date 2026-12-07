# Notes
- Broken: city aliases were case-sensitive; experience ranges used the last number; deduplication was case-sensitive.
- Fixed city normalization with whitespace cleanup and case-insensitive aliases.
- Fixed experience parsing to use the lowest (first) numeric value.
- Deduplicated case-insensitive company/title/city identities and normalized tracking URLs for incomplete records.
- Added `search(jobs, city=None, role_contains=None, fresher_only=True)` with newest-first results.
- Added a dependency-free WSGI `GET /jobs` endpoint; `city`, `q`, and `fresher_only` are supported.
- Kept the provided tests unchanged.
- Threw away: no starter behavior or job data; avoided adding a framework/dependency for this small API.
- Limits: not deployed; the endpoint runs locally and is ready for a WSGI-capable host.
