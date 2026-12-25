# Frontend image (service "web"): build the Vue app, then serve it with nginx:stable.
# Node is only used for the build; the final image is nginx:stable plus the static files.
FROM node:22-slim AS build
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:stable
COPY --from=build /src/dist /usr/share/nginx/html
COPY deploy/docker/nginx.conf /etc/nginx/conf.d/default.conf
