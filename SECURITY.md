# Security policy

Do not post credentials, customer data, exploit details containing live secrets, or confidential logs in public issues. Use GitHub's private vulnerability reporting if enabled; otherwise contact the maintainer through an established private channel and request a secure reporting method. No private reporting channel is asserted to be enabled.

Include affected version/commit, impact, reproduction using synthetic data, and suggested containment. Do not test against live systems without authorization. See [incident response](docs/incident-response.md).

Never commit real tokens, even in fixtures. Rotate exposed credentials at the provider immediately. A commit deletion is not credential revocation. Native secret scanning and push protection are recommended and must be independently enabled and verified.
