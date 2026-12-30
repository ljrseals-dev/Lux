# Lux prompt package
Common rule: cite file and line or command output. Mark anything unrun NOT RUN. Never invent measurements.
1. Audit: inventory the repo at SHA {sha}; list capabilities, defects with reproductions, and test results.
2. Science validation: compare {module} with {authoritative dataset and edition}; report error per case.
3. Implementation: deliver {milestone} only, preserving public APIs; add tests first.
4. Test generation: derive expected values independently of the implementation; include invalid inputs.
5. Security review: check untrusted files, size limits, execution and network paths.
6. PR review: verify claims against the diff and CI; block on unvalidated scientific claims.
7. Release acceptance: require passing tests, evidence per milestone and documented limits.
