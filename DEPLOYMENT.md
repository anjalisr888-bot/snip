# Deployment guide

Suggested provider: Render (not yet provisioned). Other Docker-compatible hosts can also run SNIP.

1. Review the README limitations before exposing the service publicly.
2. Create a managed PostgreSQL database and keep its connection URL private.
3. Connect the GitHub repository to a Docker web service. Select the branch containing the Dockerfile.
4. Set DATABASE_URL to the provider's PostgreSQL connection string in the service's secret environment settings.
5. Initialize a fresh database once using psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f schema.sql from a trusted environment with database access. Do not rerun this initial schema against an existing initialized database.
6. Deploy the web service using the Dockerfile. The container honors PORT (defaults to 8000).
7. Verify HTTPS, /docs, POST /shorten, a redirect and /stats/{short_code} using a harmless test URL.
8. Record the live URL and CI run link in the README after verification.

The Compose password is local-development only. Never commit hosted credentials. Provider pricing and availability must be checked before provisioning. Public deployment is pending until a hosting account and database are configured.
