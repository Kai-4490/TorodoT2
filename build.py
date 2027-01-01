# Changed Version
#!/usr/bin/env python3
"""Build the kathavan-api release artefact.

Usage (from the repository root):

    python build.py

Output:

    dist/kathavan-api-<version>.tar.gz
"""

import compileall
import gzip
import hashlib
import io
import json
import os
import shutil
import stat
import sys
import tarfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
STAGING = os.path.join(ROOT, "build", "staging")
SKIP_DIRS = {".git", "dist", "build"}
TIDY_EXTENSIONS = {".html", ".css", ".js"}


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def syntax_check():
    ok = compileall.compile_dir(
        os.path.join(ROOT, "src"),
        quiet=1
    )
    if not ok:
        sys.exit("build: syntax errors found, stopping")


def collect_files():
    found = set()

    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS
        ]

        for name in filenames:
            found.add(
                os.path.relpath(
                    os.path.join(dirpath, name), ROOT
                )
            )

    return sorted(found)


def stage(files):
    if os.path.exists(STAGING):
        shutil.rmtree(STAGING)

    for rel in files:
        src = os.path.join(ROOT, rel)
        dst = os.path.join(STAGING, rel)

        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if os.path.splitext(rel)[1] in TIDY_EXTENSIONS:
            with open(
                src, encoding="utf-8", newline=None
            ) as fin, open(
                dst, "w", encoding="utf-8", newline="\n"
            ) as fout:
                for line in fin:
                    fout.write(line.rstrip() + "\n")
        else:
            shutil.copyfile(src, dst)


def sha256_of(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return h.hexdigest()


def write_metadata(version, files):
    info = {
        "name": "kathavan-api",
        "version": version,
    }

    with open(
        os.path.join(STAGING, "BUILD-INFO.json"),
        "w",
        encoding="utf-8",
        newline="\n"
    ) as f:
        json.dump(info, f, indent=2, sort_keys=True)
        f.write("\n")

    manifest = {
        "files": {
            rel: sha256_of(os.path.join(STAGING, rel))
            for rel in sorted(files)
        }
    }

    with open(
        os.path.join(STAGING, "MANIFEST.json"),
        "w",
        encoding="utf-8",
        newline="\n"
    ) as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")


def make_tarball(version, files):
    os.makedirs(DIST, exist_ok=True)

    prefix = f"kathavan-api-{version}"
    out = os.path.join(DIST, prefix + ".tar.gz")

    members = sorted(
        files + ["BUILD-INFO.json", "MANIFEST.json"]
    )

    with open(out, "wb") as raw:
        with gzip.GzipFile(
            filename="",
            fileobj=raw,
            mode="wb",
            mtime=0
        ) as gz:
            with tarfile.open(
                fileobj=gz,
                mode="w"
            ) as tar:

                for rel in members:
                    path = os.path.join(STAGING, rel)
                    arcname = os.path.join(prefix, rel)

                    info = tar.gettarinfo(
                        path,
                        arcname=arcname
                    )

                    info.uid = 0
                    info.gid = 0
                    info.uname = ""
                    info.gname = ""
                    info.mtime = 0

                    executable = bool(
                        os.stat(path).st_mode & stat.S_IXUSR
                    )
                    info.mode = 0o755 if executable else 0o644

                    with open(path, "rb") as f:
                        tar.addfile(info, f)

    return out


def main():
    version = read_version()
    syntax_check()

    files = collect_files()
    stage(files)
    write_metadata(version, files)

    out = make_tarball(version, files)

    print(f"built {os.path.relpath(out, ROOT)}")
    print(f"sha256 {sha256_of(out)}")


if __name__ == "__main__":
    main()
