# Single-organization hub, not multi-tenant

This service manages the internal Users of one organization across that organization's many Applications. A User is one identity shared by every Application (that is what makes single sign-on possible), and there is no notion of separate tenants or customer organizations. We chose this because the goal is an organization's internal user hub, not a SaaS identity product; adding tenancy later would mean scoping every User, Application and permission record by tenant, so it is a deliberate no for now.
