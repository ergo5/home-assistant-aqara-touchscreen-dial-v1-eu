# Tests

Reserved for integration tests and sanitized fixtures after a local event transport is demonstrated. Five [offline synthetic-check tools](../tools/README.md#offline-synthetic-checks) run separately against hash-verified firmware files. Their 2,299 cases cover selected GUI arithmetic, source formatting, dispatch, routing, resource filtering and click reporting with stubs. They stop before IPC or network delivery and do not exercise hardware or Home Assistant.

`test_hap_dfu_dryrun.py` uses a fake pairing to verify the single-write runner's payload gates, live DID/build checks and raw HAP `ev=1` confirmation. It checks that a confirmed run writes exactly once and that subscription or DID failures block the write. It contacts no device and requires only the Python standard library:

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```
