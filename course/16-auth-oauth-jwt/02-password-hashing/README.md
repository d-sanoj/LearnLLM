# Passwords done right

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 2 of 10

**Goal.** Argon2id hashing with pwdlib, salting, rehash on login; user store with tests.

## Storing passwords safely

Never store passwords, and never store plain fast hashes (SHA-256) of them: GPUs test billions of guesses per second. Use a **slow, memory-hard password hash** with a per-password random **salt**:

- **Argon2id** won the Password Hashing Competition (2015) and is specified in RFC 9106 (September 2021). Its parameters (memory `m`, iterations `t`, parallelism `p`) are stored in the hash string, e.g. `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`.
- The salt makes identical passwords hash differently and defeats precomputed tables.
- Verification must take similar time whether the user exists or not, otherwise response times reveal valid usernames.
