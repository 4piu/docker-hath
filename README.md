# Hentai@Home on Docker

## Support platforms
* linux/amd64
* linux/arm64/v8
* linux/arm/v7
* linux/ppc64le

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

## Maintainer: upstream updates

The daily **Check for new upstream version** workflow reads the public Nixpkgs package version as a discovery hint. It opens at most one issue per newer version. This signal can lag upstream; it is not a trusted binary checksum source. Nixpkgs currently packages the source archive, so its hash is not interchangeable with the binary ZIP hash.

To publish an upstream update:

1. Confirm the upstream release and obtain the official **binary** ZIP SHA-256 from the client dashboard.
2. Open a pull request updating `release.json` with the stable version, checksum and `set_latest` choice.
3. PR CI checks the metadata, builds all four architectures, and tests the launcher and native runtime without starting a live client. Merging a newer reviewed version into `master` runs verification again and then publishes to both registries. Initial creation of the manifest or a change only to the latest flag does not publish; a same-version checksum change or downgrade is rejected.
4. For an intentional rebuild/first publication or one-time version override, the manual **Publish Docker image** workflow still accepts the version, checksum and latest switch. Its build is verified before pushing. Keep `release.json` current for version discovery.

The initial GHCR package may need to be made public in GitHub Packages settings. The workflow uses `GITHUB_TOKEN`; no additional registry token is necessary for GHCR.

## Changelog
2020/10/06 Graceful shutdown  
2021/06/09 DockerHUB has stopped free plan from using Autobuild feature, until i found other ways to update image, there will not have any update.  
2021/07/01 Now using Github action to build image.  
2022/06/04 Use Eclipse temurin images.
