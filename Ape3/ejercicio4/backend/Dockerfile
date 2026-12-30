# Etapa 1: Compilación
FROM eclipse-temurin:17-jdk-alpine AS build
WORKDIR /app
COPY . .
# Permiso de ejecución al wrapper de Gradle y compilación del JAR
RUN chmod +x gradlew && ./gradlew --no-daemon bootJar

# Etapa 2: Ejecución ligera
FROM eclipse-temurin:17-jre-alpine
WORKDIR /app
COPY --from=build /app/build/libs/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
