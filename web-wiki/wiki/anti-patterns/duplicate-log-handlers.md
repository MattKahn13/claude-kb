# Anti-Pattern -- Duplicate Log Handlers

**The trap:** Multiple scripts in the same process each call `logging.basicConfig(...)` or attach handlers to the root logger. Every log line gets printed twice. Sometimes more.

## Why it's tempting

- `logging.basicConfig` is the obvious idiomatic way to configure logging.
- Each script "owns" its own logging setup, so you configure in each script.
- Works fine when the script is run standalone.

## Why it fails

- When you compose two scripts (e.g. `startup_researcher.py` imports `gemini_tool.py`), both modules' `basicConfig` calls add handlers to the root logger. Root logger now has two handlers attached to stderr; every record propagates through both.
- Verified production case: `gemini_tool.py` + `startup_researcher.py` both adding root logger handlers -- log lines printed twice for the entire run.
- Worse, if one script is imported multiple times or the second is reloaded, handlers stack indefinitely (4×, 8×, ...).

## What to do instead

- **Per-module named loggers.** Each module: `log = logging.getLogger(__name__)`. No `basicConfig` calls.
- **Configure logging once, at the entry point.** Only the top-level script (the `if __name__ == "__main__":` block) calls `basicConfig`.
- **Guard with `force=False`** (the default) and check existing handlers:

  ```python
  if not logging.getLogger().handlers:
      logging.basicConfig(...)
  ```

- **For libraries that may be imported**: add a `NullHandler` to your module's logger so logs don't propagate to root by default:

  ```python
  logging.getLogger(__name__).addHandler(logging.NullHandler())
  ```

## Detection

Run any composed pipeline and watch stderr. If lines from a single `log.info(...)` call appear twice, you have stacked handlers. Quick check:

```python
import logging
print(logging.getLogger().handlers)
```

Length > 1 with the same kind of handler is the signal.

## Reference

- `reference/gemini_tool.py` + `reference/startup_researcher.py` -- the composition that triggered the issue in production.

## Related

- [[silent-failure]] -- duplicate logs make real signal harder to spot.
- [[../../skills/web-agent/SKILL]] -- pipeline composition is exactly when this hits.
