FROM debian:trixie AS install

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt update \
    && apt-get --no-install-recommends install -y gettext

FROM authelia/authelia:master
ARG TARGETOS
ARG TARGETARCH
ARG YQ_VERSION="v4.48.1"
ARG SOPS_VERSION="v3.11.0"

ADD --chmod=755 \
    https://github.com/getsops/sops/releases/download/${SOPS_VERSION}/sops-${SOPS_VERSION}.${TARGETOS}.${TARGETARCH} \
    /usr/local/bin/sops

ADD --chmod=755 \
    https://github.com/mikefarah/yq/releases/download/${YQ_VERSION}/yq_${TARGETOS}_${TARGETARCH} \
    /usr/local/bin/yq

COPY --from=install /usr/bin/envsubst /usr/local/bin/envsubst

ENV AUTHELIA_IDENTITY_VALIDATION_RESET_PASSWORD_JWT_SECRET_FILE="/secrets/AUTHELIA_IDENTITY_VALIDATION_RESET_PASSWORD_JWT_SECRET" \ 
    AUTHELIA_SESSION_SECRET_FILE="/secrets/AUTHELIA_SESSION_SECRET" \
    AUTHELIA_STORAGE_ENCRYPTION_KEY_FILE="/secrets/AUTHELIA_STORAGE_ENCRYPTION_KEY" 

COPY configuration.tmpl.yml /app/configuration.tmpl.yml

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

CMD ["/entrypoint.sh"]

EXPOSE 9091