# Errors and context managers

Module 02 · Python for AI Engineering · lesson 7 of 7

**Goal.** Custom exception hierarchy, context managers, retry-safe cleanup, ExceptionGroup.

## Fail clearly, clean up reliably

Production AI systems fail in many ways: timeouts, rate limits, malformed output. Good error handling makes failures **specific**, **recoverable where sensible** and **visible**.
