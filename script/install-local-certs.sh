#!/bin/bash
set -e

mkdir -p certs

mkcert -install

mkcert \
  -cert-file certs/privateer.localhost.pem \
  -key-file certs/privateer.localhost-key.pem \
  "privateer.localhost" \
  "*.chals.privateer.localhost" \
  "privateer.pgadmin.localhost"
