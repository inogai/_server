# \_server

A set of configurations and scripts to set up and manage my server environment.

## Deveopment

```bash
# Work on the dev branch

# Build the docker images
just build

# Run the server container
docker compose up -d

# Run the chrome browser with Host Rules
just test-chrome

## Commit and merge to main

```

## Deploy

Currently, run `just deploy` to pull the latest changes and restart the server.

Consider setting up a CI/CD pipeline for automated deployments in the future.
