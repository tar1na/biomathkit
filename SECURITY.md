# Security and privacy

Report suspected issues privately through [GitHub security advisories](https://github.com/tar1na/biomathkit/security/advisories/new). Include a release or commit identifier, affected configuration and synthetic reproduction. Exclude real records, credentials and identifying data.

The application processes inputs in memory. It does not maintain a patient database or send measurements to analytics. Responses use no-store. Optional Redis counters contain hashed identifiers, usage and expiry information. Treat these as sensitive operational data. Gate access to the host, proxy, metrics, client applications, MCP traces and any external log systems separately.

Use the [deployment guide](deploy/README.md) to configure HTTPS, keys, trusted origins and key rotation. Do not expose the local profile to untrusted users. Clinical safety, appropriate use, applicable regulatory obligations and independent validation remain deployment-specific.
