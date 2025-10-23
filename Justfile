build:
  docker buildx bake

publish: build
  docker buildx bake --push

encrypt:
  sops -e --age 'age1pqeknpv74pfneyqqlaxy7n4jursj2fmnwxwfy2t6529rrc5t5fesla8ngv' secrets.yml > secrets.enc.yml