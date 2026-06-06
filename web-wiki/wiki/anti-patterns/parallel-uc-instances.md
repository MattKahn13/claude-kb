# Anti-Pattern -- Parallel `undetected-chromedriver` in One Process

**The trap:** "I'll spawn 5 drivers in 5 threads to parallelize." Produces confusing failures: random crashes, profile-lock errors, captchas appearing in the wrong window.

## Why it's tempting

- Threading is the obvious concurrency story in Python.
- "uc is just Chrome; Chrome handles multiple windows."

## Why it fails

- **Chrome user-data directories are not concurrent.** Multiple uc instances in one process default to the same temp profile. The second one to start either crashes or corrupts the first one's state.
- **`undetected-chromedriver` patches Chrome's binary at startup.** Doing this concurrently causes race conditions on the patched binary.
- **Cookies and session state get mixed.** Save/load cookies between drivers is racy.

## What to do instead

- **Separate processes, separate `user-data-dir`.** Use `multiprocessing` or just spawn N subprocesses, each with its own `--user-data-dir=/tmp/uc-N`.
- **Sequential with shared session.** Most pipelines don't actually need parallel browsers -- they need *sequential stages on one shared browser*. See [[../primitives/shared-browser-session]].
- **HTTP-based parallelism when possible.** If you can do part of the work without a browser (via `curl_cffi` against an internal API), parallelize that part instead.

## When parallelism IS worth it

- Each worker is a separate process with its own profile dir AND its own IP (residential proxy with sticky session per worker).
- The target has no per-account or per-session anti-bot signals you care about.
- The throughput gain is real and measured, not assumed.

## Related

- [[../primitives/shared-browser-session]] -- the right pattern for most pipelines.
- [[../../skills/web-agent/SKILL]] -- calls this out as a pipeline-composition rule.
