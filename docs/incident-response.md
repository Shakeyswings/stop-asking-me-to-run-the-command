# Incident response and rollback

1. Stop unrelated changes and preserve relevant evidence without copying secrets into reports.
2. For exposed credentials, revoke or rotate at the provider; establish replacement in approved secret storage. Verify invalidation and replacement without printing values.
3. Identify affected commits, logs, builds, integrations and potential unauthorized use. History rewriting requires separate authorization and collaborator coordination; never assume deletion erases all copies.
4. For data loss, determine whether files were committed, pushed, untracked or ignored; preserve current work before recovery.
5. Recover via a focused restore or revert where appropriate; verify behavior, record the restored revision and outstanding risk.
6. For production incidents, use approved staging/test environments and explicitly authorized rollback. Avoid replaying real orders or payments.

Official reference: [Removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
