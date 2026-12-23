# Hentai@Home on Docker

Run the Hentai@Home (HatH) client in a container with Eclipse Temurin Java 17.

## Images

The same multi-platform image is available from both registries:

- [Docker Hub](https://hub.docker.com/r/d0v0b/hentaiathome): `d0v0b/hentaiathome`
- [GitHub Container Registry](https://github.com/4piu/docker-hath/pkgs/container/docker-hath): `ghcr.io/4piu/docker-hath`

Supported platforms: `linux/amd64`, `linux/arm64/v8`, `linux/arm/v7`, and `linux/riscv64` (experimental, smoke-tested under QEMU).

Use `:latest` or an upstream version tag such as `:1.6.6`. Pin an image digest if you need an immutable image. New builds no longer include `linux/ppc64le`; existing PowerPC users can pin the previous index:

```text
d0v0b/hentaiathome@sha256:415b5eb8e55f95229a3f8691cadd7206e33e19451faa16d0bb883d578f589b14
```

## Deploy

You need a HatH client ID, key, and configured TCP port, or an existing client data directory with saved credentials.

### Docker Compose (recommended)

```sh
git clone https://github.com/4piu/docker-hath.git
cd docker-hath
(umask 077; set -C; cat .env.example > .env)
```

For a fresh setup, this creates a private `.env` on POSIX filesystems and refuses to overwrite an existing file. If `.env` already exists, reuse it and restrict access (for example, `chmod 600 .env` where supported). Edit the values before starting:

```sh
docker compose up -d
```

| Variable | Description |
| --- | --- |
| `HATH_PORT` | Client's configured TCP port (must be reachable) |
| `HATH_PATH` | Persistent directory (default: `./hath`) |
| `HATH_IMAGE` | Image and tag (default: `d0v0b/hentaiathome:latest`) |
| `CLIENT_ID`, `CLIENT_KEY` | Set both on first run, or leave both empty to reuse the saved login |

### Docker CLI

Alternatively, use the same `.env` file and replace the example port and host path with your own values. For compatibility with both Docker CLI and Compose, use plain `NAME=value` entries without surrounding quotes or inline comments; values requiring interpolation or escaping may need separate configuration.

```sh
docker run -d --name hath --restart unless-stopped --stop-timeout 60 \
  -p 12345:12345/tcp \
  --env-file .env \
  -v "$PWD/hath:/hath" \
  d0v0b/hentaiathome:latest
```

For GHCR, substitute `ghcr.io/4piu/docker-hath:latest` as the image. On hosts supporting host networking, replace `-p 12345:12345/tcp` with `--network host`.

## Persistent data

Mount your client directory at `/hath`. It holds the client's configuration, saved login (`data/client_login`), cache, downloads, logs and temporary files. Restrict host access to `.env` and the mounted data directory before starting the client. Use filesystem permissions or share ACLs as appropriate, especially on mounts that do not enforce POSIX permissions.

To store the cache or downloads separately, add bind mounts at `/hath/cache` and `/hath/download`. Preserve all existing mounts when upgrading. Never run two clients against the same data directory or with the same client identity.

## Update

For Docker Compose:

```sh
docker compose pull
docker compose up -d
```

For the Docker CLI, pull the desired image, stop and remove the old container, then rerun the deployment command with the same configuration and mounts. No need to delete the old image or the persistent data.

## Maintainers

Run the [Publish Docker image](https://github.com/4piu/docker-hath/actions/workflows/Build.yml) workflow with the upstream version and trusted SHA-256 of its binary ZIP. CI verifies the build before publishing to both registries. The version tag is always updated; select `set_latest` to also update `:latest`. Pull requests build and test without publishing.
