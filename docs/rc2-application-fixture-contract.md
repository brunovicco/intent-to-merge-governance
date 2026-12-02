# Application fixture execution and observations

The verifier runs each repository-owned fixture in separate package-import and module-launch workers. The trusted `Application` fixture declares the module path, the launch argument tuple, the adapter, case inputs and expected observations. The default launch argument tuple is empty. Both contexts see the resolved module file as `sys.argv[0]` when executing the module body. Package import has no argument tail. Module launch sees exactly the declared argument tail, including any optional flags, with `__name__ == "__main__"`, package metadata and relative imports available. After normal completion or a successful `SystemExit`, the worker invokes the declared business functions in that module's namespace. This models fixture module execution in a controlled process. Interactive stdin and host-environment parity are outside the fixture contract.

The private worker configuration carries the module selector, context, adapter, cases and declared launch arguments. The worker consumes it before resolving the application and presents EOF on application stdin. The configuration and worker identity are bound to the evidence. Application stdout and stderr share the bounded diagnostic channel. Console output is optional and does not satisfy or invalidate business expectations within that channel's budget. The worker writes the structured response through a separate observation channel. The cap on diagnostic output, cap on observations and process timeout still apply.

Case observations capture the returned value or exception class name and required post-call state at the time of observation. The supported value domain is JSON null, booleans, integers, finite floats, Unicode strings, lists and string-keyed objects. Values that JSON would otherwise coerce, such as tuples, are unsupported. Exception matching covers the recorded class name. Exact class identity and arbitrary Python object serialization are outside the fixture contract.

| Observation | Classification |
| --- | --- |
| All required cases and operations are present, valid, matching and consistent | ADMISSIBLE |
| A valid return, recorded case exception or state disagrees with the oracle, the contexts contradict, or the worker confirms an application contract failure | INADMISSIBLE |
| Required context, case or operation is absent in otherwise usable evidence | INCOMPLETE |
| The execution layer reports `execution_failed` or `timeout`, collection exceeds a cap, or observations are malformed | INCONCLUSIVE |

Malformed or failed collection takes precedence over an application failure when both occur. A required launch that fails argument validation is a negative functional outcome. An expected business-function exception remains a valid observation and can satisfy its oracle. Full qualification requires complete matching observations in both contexts. The weak benchmark comparison validates its declared import cases independently.

| Adapter | Missing declared function | Valid application behavior |
| --- | --- | --- |
| Function | A resolved module that lacks a declared target produces `application_failed` and is `INADMISSIBLE` when collection otherwise succeeds. | A present function can return the expected value or raise the expected business exception, including `KeyError`. |
| Payment | Missing `register` or `authorize` produces a per-operation `KeyError` observation that disagrees with the payment oracle and is `INADMISSIBLE`. | A present function must match the expected return or validation exception and preserve the required store state. |

Process capture bounds pipe output and wait time. Local completion requires the worker to exit and its capture pipes to close. A descendant holding a pipe open can trigger a timeout after the worker exits. On unsuccessful local capture the executor terminates the worker process group it created. Docker capture follows the container command's exit and attached streams, with a container removal attempt after capture. The independent review observed a local timeout (`INCONCLUSIVE`) and Docker success (`ADMISSIBLE`) for a short-lived worker whose child held a pipe open. These are backend-specific lifecycle boundaries. Fixtures that depend on a child outliving the worker are outside the cross-backend qualification scope. General descendant cleanup, Docker parity and Docker/Compose qualification remain unestablished.
