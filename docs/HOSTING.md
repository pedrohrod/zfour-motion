# Hosting the clips on a CDN

The clips are small (largest file about 440 KB), never change once rendered and
are safe to cache forever. `make dist` gives every file a content-hashed name, so
a CDN can serve them with `immutable` caching, free egress, and an app downloads
each clip once.

## 1. Build the folder

```sh
make dist          # python3 dist.py --out dist --themes light,dark
```

Output (committed clips, nothing is rendered):

```
dist/manifest.json            catalog + paths (short cache)
dist/_headers                 Cloudflare Pages cache/CORS rules
dist/index.html               tiny landing page
dist/404.html                 answer for a missing file (without it Pages sends index.html with status 200)
dist/light/<id>-<sha8>.mp4|jpg
dist/dark/<id>-<sha8>.mp4|jpg
```

`<sha8>` is the first 8 hex characters of the SHA-256 of the file. A re-rendered
clip gets a new name; an unchanged clip keeps its name. Use `--themes studio` to
package the root `videos/` and `posters/` instead.

Real numbers for the committed library (`make dist`): 105 exercises,
210 files per theme (22.0 MiB light, 20.5 MiB dark), 424 files in total
including `manifest.json`, `_headers`, `index.html` and `404.html`, largest file 440,482 bytes.

## 2. Cloudflare Pages (recommended)

Pages limits on the free plan: 25 MiB per file and 20,000 files per deployment.
This project uses 424 files and its largest file is about 0.42 MiB, far below both.

```sh
make dist
npx wrangler pages project create <project> --production-branch main   # once
npx wrangler pages deploy dist --project-name <project> --branch main
```

Optionally add a custom domain (for example `clips.example.com`) under
Workers & Pages > `<project>` > Custom domains, or keep `<project>.pages.dev`.

Verify (replace `<host>` and a path taken from `manifest.json`):

```sh
curl -I https://<host>/manifest.json
# cache-control: public, max-age=300
curl -I https://<host>/dark/squat-xxxxxxxx.mp4
# cache-control: public, max-age=31536000, immutable
# content-type: video/mp4
# access-control-allow-origin: *
```

## 3. Cloudflare R2 (larger libraries)

Use R2 when you outgrow the Pages limits. R2 must be enabled on the account first
(dashboard > R2).

```sh
npx wrangler r2 bucket create <bucket>
# one object at a time:
npx wrangler r2 object put <bucket>/dark/squat-xxxxxxxx.mp4 \
  --file dist/dark/squat-xxxxxxxx.mp4 \
  --content-type video/mp4 \
  --cache-control "public, max-age=31536000, immutable"
```

For the whole folder, `rclone` (configured with an R2 remote) is easier:

```sh
rclone copy dist r2:<bucket> --header-upload "Cache-Control: public, max-age=31536000, immutable"
```

Upload `manifest.json` separately with `Cache-Control: public, max-age=300`
(R2 does not read `_headers`). Connect a custom domain to the bucket in the
dashboard (bucket > Settings > Custom Domains) and add a CORS rule allowing `GET`
from any origin.

## 4. Any other static host

Requirements are only:

1. `/light/*` and `/dark/*`: `Cache-Control: public, max-age=31536000, immutable`
2. `/manifest.json`: `Cache-Control: public, max-age=300`
3. CORS: `Access-Control-Allow-Origin: *` on all of the above

## 5. Consuming it in an app

1. Fetch `manifest.json` (short cache) and resolve every path against the
   manifest's own URL.
2. Pick `light` or `dark` by the UI theme.
3. Show the poster first.
4. Download the clip once to disk (the name is the cache key) and loop it muted.
5. If `hold` is true, or the user has Reduce Motion on, show only the poster.

```js
const base = 'https://clips.example.com/manifest.json'
const manifest = await (await fetch(base)).json()
const ex = manifest.exercises.find(e => e.id === 'squat')
const theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
const still = ex.hold || matchMedia('(prefers-reduced-motion: reduce)').matches
const files = ex[theme]
const video = document.createElement('video')
video.poster = new URL(files.poster, base).href
if (!still) {
  Object.assign(video, { muted: true, loop: true, playsInline: true, autoplay: true,
                         src: new URL(files.video, base).href })
}
document.body.append(video)
```

Swift sketch:

```swift
let manifestURL = URL(string: "https://clips.example.com/manifest.json")!
func localClip(_ path: String) async throws -> URL {
    let remote = URL(string: path, relativeTo: manifestURL)!.absoluteURL
    let caches = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0]
    let local = caches.appendingPathComponent(remote.lastPathComponent)  // hashed name = cache key
    if FileManager.default.fileExists(atPath: local.path) { return local }
    let (tmp, _) = try await URLSession.shared.download(from: remote)
    try FileManager.default.moveItem(at: tmp, to: local)
    return local
}
let item = AVPlayerItem(url: try await localClip(files.video))
let player = AVQueuePlayer()
let looper = AVPlayerLooper(player: player, templateItem: item)  // keep a strong reference
player.isMuted = true; player.play()
```

Updating a clip changes its file name, so clients only need to refresh the
manifest to pick it up.

## 6. Updating

```sh
# re-render, then:
make dist
npx wrangler pages deploy dist --project-name <project> --branch main
```

Old file names stay valid only as long as the host keeps them. Pages replaces the
whole deployment, so a name from an older manifest can return 404: apps should
refresh the manifest and retry before giving up on a cached path.

To avoid that during a large update, copy the files of the previous deployment into
`dist/light` and `dist/dark` before deploying (names never clash, the hash is part of
them) and leave them out again a few weeks later.

Check a new deployment on its own `<hash>.<project>.pages.dev` address first. On the
custom domain, wait about a minute before requesting the new names: a request that
arrives before the deployment has spread can leave a wrong answer in the cache under
that name. If that happens, purge those URLs (Caching > Configuration > Custom purge).
