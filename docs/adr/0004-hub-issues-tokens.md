# The hub is also the sign-in and token issuer, as a separate module

The Users API both manages the directory of Users and handles authentication (sign-in, Access Tokens, Refresh Tokens, sign-out), instead of leaving tokens to a separate identity provider. The two live in separate modules, Directory and Authentication, with a narrow seam between them, so they can be split into two services later if their very different load and change patterns demand it. Authentication follows OAuth 2 / OpenID Connect shapes using a vetted library rather than a home-grown protocol or cryptography, so Applications can use standard client libraries.

## Considered Options

- **Directory only, tokens elsewhere**: the cleaner boundary, rejected because a single hub with one set of access rules everywhere is the point of the project, and Administrators then authenticate like any other User.
- **Direct sign-in only (Application posts the User's password)**: built first as a learning step, then superseded by redirect sign-in (authorization code with PKCE) so Applications never see passwords.
