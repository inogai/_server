#!/bin/sh
# entrypoint.sh
set -euxo pipefail

# decrypt secrets
sops -d /app/secrets.enc.yml > /tmp/secrets.yml

mkdir -p /secrets

yq e '.authelia.identity_validation.reset_password.jwt_secret' /tmp/secrets.yml > "$AUTHELIA_IDENTITY_VALIDATION_RESET_PASSWORD_JWT_SECRET_FILE"
yq e '.authelia.session.secret' /tmp/secrets.yml > "$AUTHELIA_SESSION_SECRET_FILE"
yq e '.authelia.storage.encryption_key' /tmp/secrets.yml > "$AUTHELIA_STORAGE_ENCRYPTION_KEY_FILE"

rm /tmp/secrets.yml

# substitute environment variables in configuration template
envsubst < /app/configuration.tmpl.yml > /config/configuration.yml

exec authelia --config /config/configuration.yml
