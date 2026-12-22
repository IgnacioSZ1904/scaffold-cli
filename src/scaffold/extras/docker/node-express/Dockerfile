FROM node:22-alpine

WORKDIR /app
ENV NODE_ENV=production

# Primero las dependencias: Docker reutiliza esta capa
# mientras no cambie package.json.
COPY package*.json ./
RUN npm install --omit=dev
COPY src ./src

# La imagen oficial trae el usuario `node`: no ejecutar como root.
USER node

EXPOSE 3000
CMD ["node", "src/index.js"]
