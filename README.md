# Hentai@Home on Docker

## Supported platforms
* `linux/amd64`
* `linux/arm64/v8`
* `linux/arm/v7`
* `linux/riscv64` (experimental; CI smoke-tested under emulation, not on physical hardware)

PowerPC (`linux/ppc64le`) support is discontinued for new image builds. Existing deployments can pin a previously published image by digest; a new publish of the same upstream version can replace its tag.

## Container registries

- Docker Hub: `d0v0b/hentaiathome`
- GitHub Container Registry (GHCR): `ghcr.io/4piu/docker-hath`

The publish workflow builds the same multi-platform image for both registries. The upstream version (e.g. `1.6.6`) is always tagged; `latest` is updated only when selected. GHCR becomes available after the first successful publish and the package is made public if necessary.

The deployment examples below use Docker Hub. To use GHCR, replace the image name with `ghcr.io/4piu/docker-hath` (or pin a specific version with `:1.6.6`).

## Deploy

Replace `<HATH_PATH>` `<YOUR_CLIENT_ID>` `<YOUR_CLIENT_KEY>` `<PORT>` with your configurations.

### Docker Compose

Copy `.env.example` to `.env` and edit the port, persistent path and image. Supply both client credentials on the first run (or reuse the saved login). Keep `.env` private. If the saved login is already on the volume, both credential variables may be empty.

```sh
docker compose up -d
```

The container uses the existing `/hath` layout and a Java 17 LTS runtime. The launcher protects the login file on POSIX filesystems and runs Java directly so it receives Docker's stop signal. On filesystems that cannot enforce mode 0600, protect the file with host access controls.

### Run command below

```sh
#Pull image
sudo docker pull d0v0b/hentaiathome

#Run it
sudo docker run -d \
--name hath \
-p <PORT>:<PORT> \
-v <HATH_PATH>:/hath \
-e CLIENT_ID=<YOUR_CLIENT_ID> \
-e CLIENT_KEY=<YOUR_CLIENT_KEY> \
d0v0b/hentaiathome

# Or if you want to use host network stack
sudo docker run -d \
--name hath \
--net host \
-v <HATH_PATH>:/hath \
-e CLIENT_ID=<YOUR_CLIENT_ID> \
-e CLIENT_KEY=<YOUR_CLIENT_KEY> \
d0v0b/hentaiathome

# To use different cache and download path:
sudo docker run -d \
--name hath \
-p <PORT>:<PORT> \
-v <HATH_PATH>:/hath \
-v <HATH_CACHE_PATH>:/hath/cache \
-v <HATH_DOWNLOAD_PATH>:/hath/download \
-e CLIENT_ID=<YOUR_CLIENT_ID> \
-e CLIENT_KEY=<YOUR_CLIENT_KEY> \
d0v0b/hentaiathome
```

## Update

Keep the same persistent mounts and any separate cache/download mounts when recreating the container. The client login is stored in `/hath/data/client_login` on the persistent storage. You do not need to remove the old image before pulling a new one.

```sh
# Stop the container
sudo docker stop hath

# Delete the container
sudo docker rm hath

# Pull the new image
sudo docker pull d0v0b/hentaiathome

# Run new container
sudo docker run -d \
--name hath \
-p <PORT>:<PORT> \
-v <HATH_PATH>:/hath \
d0v0b/hentaiathome

# Or if you want to use host network stack
sudo docker run -d \
--name hath \
--net host \
-v <HATH_PATH>:/hath \
d0v0b/hentaiathome
```

## Maintainer

Use the manual **Publish Docker image** workflow with the upstream version and official SHA-256 for the binary ZIP. CI verifies the build and the launcher before publishing to both registries. Select the latest option only when ready to update both registries' stable tags. PR builds use the known 1.6.6 archive and do not publish.

The initial GHCR package may need to be made public in GitHub Packages settings. The workflow uses `GITHUB_TOKEN`; no additional registry token is necessary for GHCR.

## Changelog
2020/10/06 Graceful shutdown  
2021/06/09 DockerHUB has stopped free plan from using Autobuild feature, until i found other ways to update image, there will not have any update.  
2021/07/01 Now using Github action to build image.  
2022/06/04 Use Eclipse temurin images.
