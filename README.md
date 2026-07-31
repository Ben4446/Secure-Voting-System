## Secure Electronic Voting System 

A simulated end-to-end voting system demonstrating ECDSA-signed ballots and Shamir Secret Sharing for threshold-authorized tallying.

## Components

| File | Role |
|---|---|
| `ecdsa.py` | Cryptographic utilities — ECDSA keypair generation (NIST P-256), signing/verification, and signed "permit" tokens |
| `secretsharing.py` | Shamir's Secret Sharing — splits a secret into `n` shares with threshold `t`, and reconstructs it via Lagrange interpolation over the secp256r1 field order |
| `election_administrator.py` | Opens/closes the election and persists state to `election_state.json` |
| `registrar.py` | Registers eligible voters (only while the election is closed) and publishes/saves the voter list to `eligible_voters.json` |
| `voting_server.py` | Receives signed ballots, verifies eligibility/signature/one-vote-per-voter, stores ballots, and releases them for tallying only after the election closes |
| `voting_client.py` | Voter-side client — generates/loads a persistent ECC keypair per voter, signs a ballot payload, and submits it to the server |
| `tallier.py` | Tallies ballots after the election closes, gated by threshold authorization (must reconstruct the SSS secret from submitted shares and match a commitment hash) before it will release results |
| `main.py` | Demo script that wires all components together and runs a full election end-to-end |

## Election Flow

1. **Registration** — the `Registrar` registers voters while the election is closed and publishes the eligible voter list.
2. **Authority setup** — a secret is split into `n` Shamir shares with threshold `t`; a SHA-256 commitment of the secret is recorded so the `Tallier` can later verify reconstruction.
3. **Election opens** — the `ElectionAdministrator` opens the election.
4. **Voting** — each `VotingClient` signs its ballot (voter, ballot, nonce, timestamp, public key) with its ECC private key and submits it to the `VotingServer`, which rejects ballots that are unsigned/invalid, from ineligible voters, duplicate votes, or submitted while the election is closed.
5. **Election closes** — the `ElectionAdministrator` closes the election; the server persists ballots to `stored_ballots.json`.
6. **Tallying** — the `Tallier` collects at least `t` Shamir shares, reconstructs the secret, checks it against the commitment hash, and only then retrieves ballots from the server and counts votes.
7. **Results** — the `Tallier` publishes vote counts and percentages per candidate.

## Security Properties Demonstrated

- **Ballot authenticity/integrity** — every ballot is ECDSA-signed; the server verifies the signature before accepting it.
- **One voter, one vote** — the server tracks which voters have already voted and rejects repeats.
- **Eligibility enforcement** — only voters on the published, pre-election voter list can vote.
- **Time-boxed voting** — ballots are only accepted while the election is open (checked via `election_state.json`).
- **Threshold authorization for tallying** — no single party can tally votes alone; a quorum (`t` of `n`) of secret shares is required, verified against a commitment before results are released.

#### Uploaded as a part of a previous coursework for a Advanced Cyber Security Module
