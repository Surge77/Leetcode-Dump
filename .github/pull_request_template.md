## Summary

<!-- What changes and why. Link the issue it fixes, if any. -->

## Checks

- [ ] `python tools/build_index.py --check`
- [ ] `VERIFY_TIMING=1 python tools/verify/verify.py` (or the affected note keys)
- [ ] `python -m unittest discover -s tools/tests`
- [ ] `python tools/judge/judge.py --self-test`
- [ ] `npx pyright`
- [ ] `python tools/verify/java_check.py`, if a Java solution changed

## Notes and content

- [ ] Problem statements are paraphrased, not copied
- [ ] New or changed solutions have checks in `tools/verify/`, including a timed run at the maximum constraints
