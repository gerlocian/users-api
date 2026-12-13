# Strict, per-Application Sessions

A User has a separate Session with each Application, and a Session stays alive only while its Application keeps refreshing it. Access and Refresh Tokens share one lifetime, configured per Application at registration (default 1 hour): a Refresh Token expires together with its Access Token, with a grace window of about 10 seconds for network delay, so a Session nobody refreshed in time is dead and the User must Sign In again. This is a deliberate business decision, stricter than most identity providers (which let Refresh Tokens outlive Access Tokens by hours or days): an Application handling sensitive data, such as patient records, must be able to drop a User who has gone idle in it, on its own schedule, even while they stay active in another Application.

## Consequences

- Sign Out ends one Session; Sign Out Everywhere ends all of a User's Sessions. Deactivating a User implies Sign Out Everywhere.
- Applications that verify Access Tokens offline learn of a Sign Out only when the token expires (up to that Application's token lifetime); Applications needing immediate certainty use token introspection. A shorter token lifetime narrows that window and the usefulness of a stolen Access Token, at the cost of more frequent refreshes.
