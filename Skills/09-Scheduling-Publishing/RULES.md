# Rules: Scheduling & Publishing

1. No publishing, scheduling or live mode without the user's explicit yes for the exact item (Gate 5). Installing the background job needs a separate yes.
2. The runner re-checks video, distribution and publishing approvals at the moment of posting; any change blocks the post.
3. Claim before upload (ledger); never post the same `<render>@<account>` twice; never auto-retry after an upload started; check the platform first.
4. Use official APIs only. No browser automation of posting, no bypassing limits, no fake engagement. Respect YouTube's upload quota and the account's `daily_limit`.
5. Secrets stay in the Keychain. Never print or log a token; error messages must not contain one.
6. Say plainly what was NOT verified: live platform behaviour has not been tested until a real test post succeeds.
7. Unverified projects on YouTube may be locked to private until the API project is audited; tell the user if a post comes out private.
8. Publishing history is append-only.

<!-- business:v2 -->
## Business content (v2)
Do not schedule two versions of one clip on one account; do not exceed the account's daily limit; if a render's AI or music attribution requires a credit line, it must be in the metadata before approval.
