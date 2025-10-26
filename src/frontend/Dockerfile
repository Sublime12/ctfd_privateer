FROM node:20-alpine AS build

WORKDIR /app
COPY package*.json ./
# Use npm ci when a lockfile is present, otherwise fall back to npm install.
# This prevents Docker builds from failing when package-lock.json is not committed.
RUN if [ -f package-lock.json ]; then \
			npm ci --silent; \
		else \
			npm install --silent; \
		fi
COPY . .
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=${VITE_API_URL}
RUN npm run build

FROM nginx:stable-alpine AS runtime
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
