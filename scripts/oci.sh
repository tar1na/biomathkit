#!/usr/bin/env bash
# Build each platform natively, test a digest in a disposable local registry,
# then combine the original manifests and attestations without a rebuild.
set -euo pipefail
tmp=${RUNNER_TEMP:?}
command -v skopeo >/dev/null || { sudo apt-get update -qq && sudo apt-get install -y skopeo; }
registry=localhost:5000/biomathkit
start_registry(){
  docker run -d --name bmk-registry -p 127.0.0.1:5000:5000 registry:2@sha256:a3d8aaa63ed8681a604f1dea0aa03f100d5895b6a58ace528858a7b332415373
  trap 'docker stop bmk-registry >/dev/null' EXIT
  for i in {1..30}; do curl -fsS http://localhost:5000/v2/ >/dev/null && return 0; sleep 1; done
  return 1
}
digest(){
  skopeo inspect --raw --tls-verify=false "$1" | sha256sum | cut -d' ' -f1 | sed 's/^/sha256:/'
}
case "$1" in
 native)
  arch=$2
  test "$(docker version -f '{{.Server.Arch}}')" = "$arch"
  start_registry
  mkdir -p "$tmp/native"
  archive="$tmp/native/image.tar"
  docker buildx build --platform "linux/$arch" --provenance=mode=max --sbom=true \
     --build-arg "BIOMATHKIT_REVISION=$GITHUB_SHA" -t biomathkit:ci --output "type=oci,dest=$archive" .
  hash=$(digest "oci-archive:$archive")
  skopeo copy --all --preserve-digests --dest-tls-verify=false "oci-archive:$archive" "docker://$registry:$arch"
  test "$hash" = "$(digest "docker://$registry:$arch")"
  echo "$hash" > "$tmp/native/digest.txt"
  ref="$registry@$hash"
  docker pull "$ref"
  docker run --rm "$ref" python -c 'import json,os,importlib.metadata as m;assert os.geteuid()!=0;print(json.dumps({d.name:d.version for d in m.distributions()},sort_keys=True))' > "$tmp/native/inventory-$arch.json"
  uv run --locked python scripts/deployment.py --image "$ref" --out "$tmp/kit"
  bash scripts/rehearse.sh "$tmp/kit"
  jq -n --arg ref "$ref" --arg commit "$GITHUB_SHA" --arg arch "$arch" \
      '{image:$ref,commit:$commit,arch:$arch,checks:["local","https","backend-isolation","auth","cors","configuration-restart","configuration-rollback","key-rotation"]}' > "$tmp/native/checks-$arch.json"
  ;;
 merge)
  start_registry
  mkdir -p "$tmp/merged"
  refs=()
  for arch in amd64 arm64; do
    from="$tmp/tested/native-$arch"
    hash=$(cat "$from/digest.txt")
    test "$hash" = "$(digest "oci-archive:$from/image.tar")"
    skopeo copy --all --preserve-digests --dest-tls-verify=false "oci-archive:$from/image.tar" "docker://$registry:$arch"
    skopeo inspect --raw --tls-verify=false "docker://$registry@$hash" > "$tmp/$arch.json"
    cp "$from/"*.json "$tmp/merged/"
    refs+=("$registry@$hash")
  done
  docker buildx imagetools create -t "$registry:merged" "${refs[@]}"
  ref="$registry@$(digest "docker://$registry:merged")"
  skopeo inspect --raw --tls-verify=false "docker://$ref" > "$tmp/merged/index.json"
  diff <(jq -r '.manifests[].digest' "$tmp/merged/index.json" | sort) \
       <(jq -r '.manifests[].digest' "$tmp/amd64.json" "$tmp/arm64.json" | sort)
  docker buildx imagetools inspect "$ref" --format '{{json .SBOM}}' > "$tmp/merged/sbom.json"
  docker buildx imagetools inspect "$ref" --format '{{json .Provenance}}' > "$tmp/merged/provenance.json"
  for arch in amd64 arm64; do
    jq -e --arg a "$arch" '[.manifests[]|select(.platform.os=="linux" and .platform.architecture==$a)]|length==1' "$tmp/merged/index.json"
    jq -e --arg p "linux/$arch" '.[$p]|[..|objects|select(has("spdxVersion") or has("bomFormat"))]|length>0' "$tmp/merged/sbom.json"
    jq -e --arg p "linux/$arch" '.[$p]|[..|objects|select(has("buildType"))]|length>0' "$tmp/merged/provenance.json"
  done
  skopeo copy --all --preserve-digests --src-tls-verify=false "docker://$ref" "oci-archive:$tmp/merged/image.tar"
  test "${ref#*@}" = "$(digest "oci-archive:$tmp/merged/image.tar")"
  echo "digest=${ref#*@}" >> "$GITHUB_OUTPUT"
  ;;
 publish)
  image="ghcr.io/${GITHUB_REPOSITORY,,}"
  tested="$tmp/merged/image.tar"
  test "$(digest "oci-archive:$tested")" = "$TESTED_DIGEST"
  printf '%s' "$GH_TOKEN" | skopeo login --username "$GITHUB_ACTOR" --password-stdin ghcr.io
  for tag in "sha-$GITHUB_SHA" "${GITHUB_REF_NAME#v}"; do
    skopeo copy --all --preserve-digests "oci-archive:$tested" "docker://$image:$tag"
    test "sha256:$(skopeo inspect --raw "docker://$image:$tag" | sha256sum | cut -d' ' -f1)" = "$TESTED_DIGEST"
  done
  echo "image=$image@$TESTED_DIGEST" >> "$GITHUB_OUTPUT"
  ;;
 *) exit 2 ;;
esac
