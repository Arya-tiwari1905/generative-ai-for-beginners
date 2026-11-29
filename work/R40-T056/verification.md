# Verification Evidence: R40-T056

## Tool Versions

- Python: `Python 3.14.2`
- Test Runner: `python3 -m unittest discover -s 14-the-generative-ai-application-lifecycle/applied-labs/r40-t056 -p "test_*.py" -v`

## Unit Test Suite

Command:
```bash
python3 -m unittest discover -s 14-the-generative-ai-application-lifecycle/applied-labs/r40-t056 -p "test_*.py" -v
```

Result:
- Exit code: `0`
- Tests run: `8` (`OK` in `0.154s`)
- Includes: normal redacted summary without launch, boundary empty `args`/`env`, missing `command` failure, single-string `args` failure, non-string arg / invalid `env` failure, extracted `redact_env_values` responsibility, before/after equivalence between `validate_launch_config_baseline` and `validate_launch_config`, and fresh-process CLI exit-code checks.

## Scenario Checks (Fresh Process)

| Scenario | Input | Expected | Actual | Exit Code |
| :--- | :--- | :--- | :--- | :--- |
| Normal (default fixture) | `DEFAULT_FIXTURE` (`command`: `"python3"`, `args`: `["-m", "http.server", "8080"]`, `env`: `{"LOCAL_MODEL_ENDPOINT": "...", "MODEL_API_KEY": "..."}`) | `status: "valid"`, `launched: false`, both env values `"***REDACTED***"` | Exact match (`status: "valid"`, `launched: false`, both env values `"***REDACTED***"`) | `0` |
| Boundary (empty args, omitted env) | `{"command": "uvicorn", "args": []}` | `status: "valid"`, `launched: false`, `args: []`, `env: {}`, `env_keys: []` | Exact match | `0` |
| Failure (missing command) | `{"args": ["-m", "http.server"]}` | Non-zero exit, `status: "error"`, missing command message | `{"status": "error", "error": "Missing or invalid 'command': expected a non-empty string."}` | `1` |
| Failure (single string args) | `{"command": "python3", "args": "-m http.server 8080"}` | Non-zero exit, `status: "error"`, single string args message | `{"status": "error", "error": "Invalid 'args': expected an argument array (list of strings), not a single string."}` | `1` |
| Negative check (deliberate wrong assertion) | Assert `s["env"]["MODEL_API_KEY"] == "demo-secret-key-not-real"` | Non-zero exit (`AssertionError`) | `AssertionError` | `1` |
