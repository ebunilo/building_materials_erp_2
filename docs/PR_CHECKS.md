## Backend - Lint and Type Check (mypy type check)

app/core/config.py:77: error: Unused "type: ignore" comment  [unused-ignore]
app/core/logging.py:41: error: Unused "type: ignore" comment  [unused-ignore]
app/core/logging.py:41: error: Returning Any from function declared to return "BoundLogger"  [no-any-return]
app/core/logging.py:41: note: Error code "no-any-return" not covered by "type: ignore" comment
app/modules/platform/tasks.py:10: error: Untyped decorator makes function "process_outbox_events" untyped  [misc]
app/modules/maintenance/tasks.py:10: error: Untyped decorator makes function "check_maintenance_alerts" untyped  [misc]
app/modules/accounting/tasks.py:10: error: Untyped decorator makes function "recalculate_customer_aging" untyped  [misc]
app/core/redis_client.py:17: error: Call to untyped function "from_url" in typed context  [no-untyped-call]
app/core/security.py:79: error: Unused "type: ignore" comment  [unused-ignore]
app/core/security.py:79: error: Returning Any from function declared to return "dict[str, object]"  [no-any-return]
app/core/security.py:79: note: Error code "no-any-return" not covered by "type: ignore" comment
Found 9 errors in 7 files (checked 47 source files)
Error: Process completed with exit code 1.

## Backend - Security Scan (bandit sast)

[main]	INFO	profile include tests: None

[main]	INFO	profile exclude tests: B101

[main]	INFO	cli include tests: None

[main]	INFO	cli exclude tests: None

[main]	INFO	using config: pyproject.toml

[main]	INFO	running on Python 3.12.13

Run started:2026-07-21 12:32:55.145024+00:00

Test results:

>> Issue: [B104:hardcoded_bind_all_interfaces] Possible binding to all interfaces.

Severity: Medium   Confidence: Medium

CWE: CWE-605 (https://cwe.mitre.org/data/definitions/605.html)

More Info: https://bandit.readthedocs.io/en/1.9.4/plugins/b104_hardcoded_bind_all_interfaces.html

Location: app/core/config.py:26:20

25	    # API

26	    API_HOST: str = "0.0.0.0"  # noqa: S104

27	    API_PORT: int = 8000

--------------------------------------------------

Code scanned:

Total lines of code: 605

Total lines skipped (#nosec): 0

Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:

Total issues (by severity):

Undefined: 0

Low: 0

Medium: 1

High: 0

Total issues (by confidence):

Undefined: 0

Low: 0

Medium: 1

High: 0

Files skipped (0):

Error: Process completed with exit code 1.

## Frontend - Lint & Type Check (set up Node.js)

Node 20 is being deprecated. This workflow is running with Node 24 by default. If you need to temporarily use Node 20, you can set the ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION=true environment variable. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

- Run actions/setup-node@v4

Attempting to download 20...

(node:2251) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.

(Use `node --trace-deprecation ...` to show where the warning was created)

Acquiring 20.20.2 - x64 from https://github.com/actions/node-versions/releases/download/20.20.2-23521894959/node-20.20.2-linux-x64.tar.gz

Extracting ...

/usr/bin/tar xz --strip 1 --warning=no-unknown-keyword --overwrite -C /home/runner/work/_temp/d80961b4-bd9b-42cd-b8d9-55870e8d6188 -f /home/runner/work/_temp/ca22f27c-cac2-4906-9977-23e80e34ed77

Adding to the cache ...

- Environment details

/opt/hostedtoolcache/node/20.20.2/x64/bin/npm config get cache

/home/runner/.npm

Error: Some specified paths were not resolved, unable to cache dependencies.

## Frontend - Tests (set up Node.js)

Node 20 is being deprecated. This workflow is running with Node 24 by default. If you need to temporarily use Node 20, you can set the ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION=true environment variable. For more information see: https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/

- Run actions/setup-node@v4

Attempting to download 20...

(node:2265) [DEP0040] DeprecationWarning: The `punycode` module is deprecated. Please use a userland alternative instead.

(Use `node --trace-deprecation ...` to show where the warning was created)

Acquiring 20.20.2 - x64 from https://github.com/actions/node-versions/releases/download/20.20.2-23521894959/node-20.20.2-linux-x64.tar.gz

Extracting ...

/usr/bin/tar xz --strip 1 --warning=no-unknown-keyword --overwrite -C /home/runner/work/_temp/726708bf-95eb-4345-8cd6-f9882748536b -f /home/runner/work/_temp/a4d65b15-4538-4f31-8e4d-c89290010793

Adding to the cache ...

- Environment details

/opt/hostedtoolcache/node/20.20.2/x64/bin/npm config get cache

/home/runner/.npm

Error: Some specified paths were not resolved, unable to cache dependencies.
