set dotenv-filename := ".env"
set export := true

build:
  docker buildx bake

publish:
  docker buildx bake --push

encrypt:
  sops -e --age 'age1pqeknpv74pfneyqqlaxy7n4jursj2fmnwxwfy2t6529rrc5t5fesla8ngv' secrets.yml > secrets.enc.yml

deploy:
  scp -P ${REMOTE_PORT} docker-compose.yml ${REMOTE_USER}@${REMOTE_HOST}:${REMOTE_DIR}/docker-compose.yml
  scp -P ${REMOTE_PORT} .env.prod ${REMOTE_USER}@${REMOTE_HOST}:${REMOTE_DIR}/.env
  ssh -p ${REMOTE_PORT} ${REMOTE_USER}@${REMOTE_HOST} "cd ${REMOTE_DIR} && docker compose pull && docker compose up -d"

test-chrome:
  chromium --user-data-dir=/tmp/chrome-test-profile --host-resolver-rules="MAP *.${SWAG_DOMAIN} 127.0.0.1" "wakapi.${SWAG_DOMAIN}"
  rm -rf /tmp/chrome-test-profile
