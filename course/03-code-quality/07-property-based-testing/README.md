# Property-based testing

Module 03 · Code Quality & Enterprise Project Structure · lesson 7 of 10

**Goal.** Hypothesis strategies and invariants on chunking and normalisation helpers.

## Let the computer find your edge cases

Example-based tests check the inputs you thought of. **Property-based testing** states a rule that must hold for *all* inputs and lets a library generate hundreds of them, then **shrinks** a failure to the smallest example. It began with **QuickCheck** (Haskell, Claessen and Hughes, 1999/2000). **Hypothesis** (David MacIver, first released 2013) brings it to Python.
