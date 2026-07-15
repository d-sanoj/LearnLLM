# Passwords done right

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 2 of 10

**Goal.** Argon2id hashing with pwdlib, salting, rehash on login; user store with tests.

## Storing passwords safely

Never store passwords, and never store plain fast hashes (SHA-256) of them: GPUs test billions of guesses per second. Use a **slow, memory-hard password hash** with a per-password random **salt**:

- **Argon2id** won the Password Hashing Competition (2015) and is specified in RFC 9106 (September 2021). Its parameters (memory `m`, iterations `t`, parallelism `p`) are stored in the hash string, e.g. `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`.
- The salt makes identical passwords hash differently and defeats precomputed tables.
- Verification must take similar time whether the user exists or not, otherwise response times reveal valid usernames.

**Rehash on login.** When you raise the cost parameters, old hashes still verify. `pwdlib`'s `verify_and_update` returns a new hash when the stored one is outdated, so you upgrade users transparently at their next login.

## Code

`passwords.py` builds a small user store on `pwdlib` with Argon2id: register, authenticate (with a dummy verification for unknown users) and automatic rehash when parameters change. Tests use cheap parameters so they run quickly.

## Exercises

1. Measure hashing time for `m=19456` vs `m=65536` KiB.
2. Add a lockout after five failed attempts and test it.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-password-hashing
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Argon2 (PHC winner, 2015), RFC 9106 (Sep 2021)
