# ---------- Etapa 1: compilación ----------
FROM eclipse-temurin:17-jdk-alpine AS builder

WORKDIR /app

# Copiamos primero el código fuente
COPY src/ ./src/

# Compilamos los .class en /app/out
RUN javac -d out src/bully/*.java

# ---------- Etapa 2: ejecución ----------
FROM eclipse-temurin:17-jre-alpine

WORKDIR /app

# Copiamos solo los .class compilados desde la etapa anterior
COPY --from=builder /app/out ./out

# Comando por defecto al ejecutar el contenedor
CMD ["java", "-cp", "out", "bully.Main"]