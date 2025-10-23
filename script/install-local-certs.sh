#!/bin/bash
mkcert -install
mkcert privateer.localhost privateer.pgadmin.localhost
mv privateer.localhost+1.pem certs/
mv privateer.localhost+1-key.pem certs/
