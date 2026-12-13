# Storage split across Postgres and Redis, behind Repositories and a Unit of Work

Directory data (Users, Applications, Settings, Application Data, Permissions, Roles, Groups) lives in Postgres; short-lived authentication state (Sessions and Refresh Tokens) lives in Redis, where sign-in, refresh and sign-out are fast and expiry is native. Services never see either store: they talk to Repository interfaces and commit through a Unit of Work, which decides where each write goes and in what order. This deliberately mirrors a production system that must keep several storage backends consistent behind one service layer; here the second backend exists for a real reason rather than a migration.

## Consequences

- Some operations span both stores with no shared transaction (deactivating a User must mark them in Postgres and revoke their Refresh Tokens in Redis). The Unit of Work owns that ordering and recovery; services must not.
- Every Repository also has an in-memory implementation, selected by configuration, so CI runs the full test suite with no databases. The same suite runs against real Postgres and Redis locally, because the in-memory versions can drift from real behaviour (constraints, transactions, expiry). Do not delete the in-memory implementations as dead code.
