# Velta F-Droid repository

An F-Droid repository for [Velta](https://github.com/pbuzdin/velta), the
Delta Chat client. It serves the signed APKs from the
[Velta GitHub releases](https://github.com/pbuzdin/velta/releases), so you get
updates right after a release, without waiting for an F-Droid source build.

## Add the repository

On your phone, open this link, or scan the QR code with F-Droid,
Droid-ify or Neo Store:

**[fdroidrepos://pbuzdin.github.io/velta-fdroid/repo?fingerprint=1C2E8C4127071DA491BFBD6FA569D8A8677EC9408FFC3D3F845943A4B54D637D](fdroidrepos://pbuzdin.github.io/velta-fdroid/repo?fingerprint=1C2E8C4127071DA491BFBD6FA569D8A8677EC9408FFC3D3F845943A4B54D637D)**

<img src="fdroid-qr.png" alt="QR code for the Velta F-Droid repository" width="240">

Or add it by hand:

- Address: `https://pbuzdin.github.io/velta-fdroid/repo`
- Fingerprint (SHA-256): `1C2E8C4127071DA491BFBD6FA569D8A8677EC9408FFC3D3F845943A4B54D637D`

Always check the fingerprint. Then search for **Velta** and install it.

Already installed Velta from GitHub? F-Droid updates it in place: the APKs are
the same ones, signed with the same key.

The repository has arm64 builds only, the same as the releases. It keeps the
last three stable releases. Test builds are never published here.

## How it works

- `.github/workflows/publish.yml` downloads the APKs of the latest three
  stable releases (`Velta-<version>-arm64.apk`, no pre-releases or test
  builds), runs `fdroid update` to make a signed index (index-v1, index-v2,
  entry.jar) and deploys it to GitHub Pages. APKs are never committed here.
- It runs when the Velta release workflow sends a `velta-release`
  repository_dispatch, every day at 04:17 UTC as a fallback, and by hand
  from the Actions tab.
- App text is in `metadata/org.velta.yml`, icon and screenshots in
  `metadata/org.velta/en-US/`. Each version's "What's new" comes from its
  GitHub release notes.

## Signing

The index is signed with the repo key. The workflow reads it from these
Actions secrets:

| Secret | What |
|---|---|
| `FDROID_KEYSTORE_B64` | base64 of the PKCS#12 keystore (alias `velta-fdroid`) |
| `FDROID_KEYSTORE_PASS` | keystore password |
| `FDROID_KEY_PASS` | key password |

Keep an offline backup of the keystore. A new key means a new fingerprint,
and everyone has to add the repository again.

## License

GPL-3.0-only, the same as Velta.
