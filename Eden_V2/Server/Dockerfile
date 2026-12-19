# The Last Cipher of Eden, version 2: the server image (for the Render web service).
# Build from the folder Eden_V2 (the build context), because the image also needs the scripts of ../Database:
#   docker build -f Server/Dockerfile -t eden-server .
# (This file could not be built on the computer where it was written: Docker is not installed there. Check it on the first deploy.)
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY Server/Directory.Build.props Server/
COPY Core/Eden.Core/*.csproj Core/Eden.Core/
COPY Server/src/Eden.Server.Domain/*.csproj Server/src/Eden.Server.Domain/
COPY Server/src/Eden.Server.Data/*.csproj Server/src/Eden.Server.Data/
COPY Server/src/Eden.Server.Api/*.csproj Server/src/Eden.Server.Api/
COPY Database/*.sql Database/
RUN dotnet restore Server/src/Eden.Server.Api/Eden.Server.Api.csproj
COPY Server/src Server/src
COPY Core/Eden.Core Core/Eden.Core
COPY Content/ Content/
RUN dotnet publish Server/src/Eden.Server.Api/Eden.Server.Api.csproj -c Release -o /app --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS run
WORKDIR /app
COPY --from=build /app .
# Render sets PORT; the program listens on it. Never run as root.
USER $APP_UID
ENTRYPOINT ["dotnet", "Eden.Server.Api.dll"]
