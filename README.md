# Practice 3: Hash Functions and Password Storage

**20357 Cryptography** · Bachelor in Data Science and Engineering · Universidad CEU San Pablo · Academic year 2026/27

Guadalupe Rial · Individual submission (no pair)

---

## 1. How to run everything

All commands are run from the main project folder. Only the Python standard library (3.11 or later) is used, except where the handout allows `hashlib`: to check my own output, and throughout Part D.

### Structure

```
sha256.py  mac.py  forge.py  measure.py  crack.py
README.md  tests/
```

### Tests

```
python3 tests/test_padding.py -v      # A1
python3 tests/test_sha256.py -v       # A2
python3 tests/test_a3.py -v           # A3
python3 tests/test_avalanche.py -v    # B1
python3 tests/test_collision.py -v    # B2
python3 tests/test_forge.py -v        # C1
python3 tests/test_hmac.py -v         # C2
python3 tests/test_crack.py -v        # D1
```

All tests can also be run at once with `python3 -m pytest tests -v`.

### Report measurements

Each program reproduces one of the measurements in this report and prints its tables. They all use a fixed random seed, so they give the same numbers every run.

- `python3 measure.py` — B1 and B2. First it runs the avalanche experiment: 1000 times it takes a random message, flips a single bit, and counts how many output bits change. It prints the mean, minimum, maximum and an 8-bit histogram. Then it searches for real collisions on SHA-256 truncated to 16, 20, 24, 28, 32 and 36 bits. For each width it reports how many hashes were needed and compares it with the birthday bound, and finally fits the slope of log2(hashes) against n. The run takes about 90 seconds, almost all of it in the 36-bit case (around 400,000 hashes with a pure-Python SHA-256).
- `python3 mac.py` — C2. Builds an HMAC tag and shows that the length extension attack from C1 does not verify against it.
- `python3 crack.py` — D1. Recovers the eight passwords from the dictionary and prints the count and the time taken.

---

## 2. A3: What a SHA-256 digest reveals

Part A3 extends `sha256` so that it can start from a given state instead of the fixed initial value, and adds `state_from_digest`, which turns a 32-byte digest back into the eight state words.

The handout provides three check values with `base = b"the first part"`. Two of them give the same result: resuming the hash from the digest (treating it as the state, with `already = 64`, and then hashing `b"and the rest"`), and hashing the message directly as `base + padding(len(base)) + b"and the rest"`.

They match because **a SHA-256 digest is the complete internal state of the function**. The 32 bytes of a digest are exactly the eight state words left after the last block, written out as bytes. Resuming from the digest is therefore the same as continuing to hash the message with its padding already in place, because both start from the very same state.

What this reveals is that a digest hides nothing about that state: anyone who holds it can continue the computation from where it stopped, without knowing the original message. This is precisely the weakness that the length exxtension attack in Part C relies on.

There is one subtlety. When resuming, the final padding must encode the total length of the message, so `sha256` computes `padding(already + len(data))`. Because `already` is always a multiple of 64 (a whole number of blocks already absorbed), the number of padding bytes still comes out correctly.

---

## 3. B1: The avalanche effect

A good hash should be highly sensitive: changing the smallest part of the input should change about half of the output. `avalanche` measures this. For each trial it takes a random message, flips a single random bit, hashes both the original and the modified message, and counts how many of the 256 output bits differ. The difference is found by XOR-ing the two digests byte by byte and counting the bits set to 1. The function returns the list of counts, one per trial, from which the mean, minimum, maximum and histogram are computed.

Running `measure.py` over 1000 trials with 32-byte messages, we obtain:

- **Mean:** 128.157 bits changed (out of 256)
- **Minimum:** 102 · **Maximum:** 159
- **Theory predicts:** 128 (half of the output bits)
- **Distance from the prediction:** about 0.16 bits

Histogram (8-bit bins):

| Bin | Count |
|---|---|
| 96–103 | 1 |
| 104–111 | 14 |
| 112–119 | 118 |
| 120–127 | 336 |
| 128–135 | 359 |
| 136–143 | 140 |
| 144–151 | 28 |
| 152–159 | 4 |

The distribution is a bell centred on 128. The mean lands only 0.16 bits away from the theoretical value, which confirms that flipping one input bit changes, on average, half of the output. The spread between the minimum and the maximum is the natural noise of a 1000-trial experiment, not a flaw.

---

## 4. B2: The birthday bound

The birthday bound says that collisions appear far sooner than one might expect. A hash of n bits has 2^n possible outputs, so intuitively one might think about 2^n attempts are needed for two to collide. In fact, a collision becomes likely after only about 2^(n/2) attempts — the square root of the total. It is the same effect as the classic result that, in a room of only 23 people, two of them probably share a birthday. The exact expected number carries a small constant factor, sqrt(pi/2) ≈ 1.25, giving the prediction 1.25 · 2^(n/2).

`truncate` keeps the top n bits of the digest by reading the 32 bytes as a single integer and shifting it right by 256 − n. `find_collision` hashes the decimal strings "0", "1", "2", … in order, stores each truncated digest in a dictionary, and stops the first time a value repeats, returning the two colliding strings and the number of hashes computed.

Running `measure.py`, we obtain the following table:

| n  | string 1 | string 2 | hashes  | prediction (1.25 · 2^(n/2)) | ratio |
|----|----------|----------|---------|-----------------------------|-------|
| 16 | 157      | 251      | 252     | 321                         | 0.785 |
| 20 | 270      | 1877     | 1878    | 1283                        | 1.463 |
| 24 | 4163     | 8864     | 8865    | 5134                        | 1.727 |
| 28 | 16095    | 23815    | 23816   | 20534                       | 1.160 |
| 32 | 69235    | 95303    | 95304   | 82137                       | 1.160 |
| 36 | 63964    | 393644   | 393645  | 328549                      | 1.198 |

**Fitted slope of log2(hashes) against n:** 0.5105 (theory: 0.5).

As the output grows wider, the number of hashes needed grows very fast, so we take log2 of each count to make the growth easier to read. When log2(hashes) is plotted against n, the six points fall almost on a straight line, and the slope of that line is 0.5105. The theory predicts a slope of 0.5: since the birthday bound is about 2^(n/2) hashes, taking log2 gives n/2, that is, 0.5 times n. In plain terms, each extra output bit roughly doubles the number of hashes needed to find a collision, and my measured slope (0.5105) matches that prediction closely.

**Is a single measurement per width enough to tell theory and measurement apart?** No. The "ratio" column (measured hashes divided by the prediction) should be close to 1 if theory and measurement agreed exactly, but mine swing between 0.785 and 1.727. This is because finding a collision is a matter of chance: a single search can happen early or late, so one run alone can land well above or below the expected value. To check the prediction reliably, each width would need to be repeated several times and averaged, so that the random swings cancel out. The slope, however, is reliable even from a single run per width, because it is computed from all six points together, and the huge growth in the counts (from 252 to nearly 400,000) outweighs the noise in any individual point.

---

## 5. C1 and C2: Forging a MAC

### C1 — The length-extension forgery

The server authenticates messages with `naive_mac(key, msg) = sha256(key + msg)`. We are given an intercepted message, its tag, and the length of the key (18 bytes), but not the key itself. From only this, `forge` builds a new message ending in `&role=admin` and a tag that the server accepts.

The attack works because of what A3 showed: a tag is simply the internal state of SHA-256 at the point where it stopped. The intercepted tag is the state right after the server hashed `key + msg` and its padding. That padding (called the glue) depends only on the length of `key + msg`, which we know, so we can recompute it exactly with `padding(keylen + len(msg))`. `forge` then rebuilds the state from the tag with `state_from_digest`, tells `sha256` how many bytes were already processed (`keylen + len(msg) + len(glue)`), and simply keeps hashing our own suffix. The result is a valid tag that we produced without ever seeing the key.

Running `forge.py` on the challenge gives:

- **Glue padding inserted:** 68 bytes
- **Extended message length:** 121 bytes
- **Extended message (hex):**
  `757365723d73747564656e7426726f6c653d677565737426657870697265733d323032362d31322d333180000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001e026726f6c653d61646d696e`
- **Forged tag:**
  `b0464fec2a6ca6532b99e20da7f485d4ca0fb3ac10d39e0746d4c243b119d4d0`

The forged tag is accepted by `naive_verify`, which compares tags with `hmac.compare_digest` instead of `==`. The reason to avoid `==` is that it stops at the first byte that differs, so a tag that is almost correct takes slightly longer to reject than one that fails immediately. An attacker could measure those tiny time differences to guess the tag one byte at a time. `compare_digest` always takes the same time, whatever the input, so it does not leak that information.

**If the key length had not been given,** I would simply try one length after another (0, 1, 2, …). Each guess produces a different extended message and tag, and the server accepts exactly one of them; that guess is the real key length. Since keys are usually short, a few dozen tries are enough.

### C2 — HMAC

`hmac_sha256` implements HMAC over my own SHA-256, following RFC 2104. Unlike the naive MAC, HMAC mixes the key into the message twice. It first shortens the key with SHA-256 if it is longer than one block, pads it with zeros to 64 bytes, and then computes two nested hashes: an inner one, `sha256((key XOR ipad) + msg)`, and an outer one over that result, `sha256((key XOR opad) + inner)`, where ipad and opad are two fixed padding constants. It matches the three published vectors, and running the C1 attack against an HMAC tag of the same message fails (`mac.py` prints `False`).

**Why the outer hash stops the attack.** The length-extension attack needs the tag to be the internal state after `key + msg`, so that the computation can be continued without the key. With HMAC this is no longer true: the tag comes out of the outer hash, so what the attacker sees is not the state of `key + msg` but a value already wrapped by a second use of the key. The attacker can still rebuild that state from the tag, but cannot continue the computation, because finishing the outer hash would require `key XOR opad`, which depends on the secret key. The key coming back at the very end is what closes the door.

---

## 6. D1: Password storage

### Recovering the unsalted hashes

`crack_unsalted` runs a dictionary attack. It takes a list of common passwords, hashes each one once, and stores the results as `hash → password`. Then it looks up each of the eight target hashes in that table: if a hash is there, the matching password is recovered. Hashing each word only once, instead of once per target, is what makes attacking unsalted hashes so cheap.

Running `crack.py` recovers all eight passwords:

| Hash (start) | Password |
|---|---|
| 6382deaf… | football |
| a941a4c4… | sunshine |
| 203b70b5… | trustno1 |
| a9c43be9… | dragon   |
| e4ad93ca… | iloveyou |
| 65e84be3… | qwerty   |
| 000c2854… | monkey   |
| 1c8bfe8f… | letmein  |

- **Dictionary size:** 97 common passwords
- **Hashes computed:** 97 (one per word, reused for all eight targets)
- **Time:** under 1 ms

### The salt questions

The salting scheme used here is `sha256(salt + password)`, with the salt treated as text.

**Two users with the password `123456` and no salt produce the same row.** Without a salt, the same password always produces the same hash, so both users store exactly this value: 8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92

The database itself gives away that the two users share a password.

**The same password with two different salts produces two different rows:**
salt = a3f1c0d94e2b7865 hash = a62dfdccc4aa9b56d6be785b0c9b5974c49d8e7180dc1bfe49017d22453f156a
salt = 7b2e4f81cc09a512 hash = bf290bfb88919afe7dd427fe95a90337e9aef8dd0b9d425e8f7d7dda1446dbb0

The password is still `123456` in both cases, but because each row mixes in a different salt, the hashes look completely unrelated, and it is no longer possible to see that the two users share a password.

**How many hashes a per-user salt would cost the attacker.** Without a salt, I computed only 97 hashes (one per dictionary word) and reused them against all eight users. With a different salt for each of 500 users, the whole dictionary has to be hashed again for every salt, so the attacker needs 97 × 500 = 48,500 hashes.

**What the salt destroys and what it does not.** The salt destroys the attacks that reuse work across users: precomputed tables, rainbow tables, and cracking everyone at once, since every salt forces the dictionary to be rebuilt from scratch. It does not destroy a targeted attack on one user with a weak password: a dictionary still finds `iloveyou`; the attacker just has to hash the dictionary with that single user's salt.


---

## 7. Conclusion: a secure primitive is not a secure construction

Part A built a SHA-256 that passes every check value in the handout and matches `hashlib` on random inputs: it is a secure primitive. Part C then broke a MAC built from that very same hash, `sha256(key + msg)`, **without finding a single collision**, simply by resuming the hash from the published tag. HMAC uses the exact same SHA-256 and resists the attack.

The lesson is that a secure primitive does not guarantee a secure construction. The naive MAC uses a flawless hash in the wrong way: it leaves the internal state exposed in the tag. HMAC uses the same hash in the right way: the outer hash hides that state behind the key. The security lives in how the pieces are combined, not only in whether the pieces themselves are good.

---

## 8. What does not work or has limits

- **Variance in B2.** As explained in section 4, a single collision search per width is noisy, so the per-width ratios should not be read as precise estimates of the constant 1.25.

---

## 9. LLM assistance declaration

I used Claude (claude.ai) as an assistant across all four parts of the practice. For the standard algorithms (SHA-256, HMAC) I asked it to walk me through the specification step by step, so that I could follow each function back to FIPS 180-4 or RFC 2104 and justify every line. It also helped me refine my own functions, suggesting clearer and more efficient versions once they already worked. I ran all the measurements myself, and every number in the tables of this report comes from my own executions.

- **`sha256.py`.** Claude explained the parts of the FIPS 180-4 specification I needed — the padding rules, the compression function (message schedule, logical functions and round loop) — and the reasoning behind each one, and provided the constant tables. It also helped me simplify the compression function so it was easier to read and justify. I verified the result against the handout's published vectors and against `hashlib` on random inputs.
- **`measure.py`.** Claude explained the theory behind the two experiments — the avalanche effect (B1) and the birthday bound (B2) — and guided me on how to measure them, including what the fitted slope means and why a single collision search per width is too noisy to trust on its own.
- **`mac.py` and `forge.py`.** Claude explained the length-extension attack and why HMAC resists it, connecting it to the idea from A3 that a digest is the internal state of the hash. It also checked that the forged tag verifies for a key I chose myself, confirming that the attack works without knowing the real key.
- **`crack.py`.** Claude explained how a dictionary attack and salting work, and helped me reason through the answers to the salt questions.
- **`tests/`.** Claude helped me set up the test files.
- **This README.** I asked Claude to phrase the report in a clear and formal academic register, without changing any of the measurements or conclusions.