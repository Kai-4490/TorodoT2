# Task 2: Reproducible Release Build

## Code and changes

### Compare the two uploads

    python inspect_artifact.py --diff ../../evidence/upload-1/kathavan-api-2.14.0.tar.gz ../../evidence/upload-2/kathavan-api-2.14.0.tar.gz

    A  ../../evidence/upload-1/kathavan-api-2.14.0.tar.gz
       sha256 120f47b4caafed4cdcb0920b8556dd1cd1313d202aa42b7711ee6a1a42728b88
    B  ../../evidence/upload-2/kathavan-api-2.14.0.tar.gz
       sha256 45f1b16987556cf9ac9c7a25d6b259e21d6e916c7e1865c06dff8b86c02c9564

### Production check (`--against`, prod-api-01 checksums)

| Upload | Result |
|---|---|
| Upload 1 | 3 hashes matched, 28 differed |
| Upload 2 | All 31 hashes matched |

Both reported NO MATCH because production has an extra `.deployed` file that is in neither upload.

## Changes in build.py

### 1. Removed changing build metadata

Before:

    "built_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    "build_id": str(uuid.uuid4()),
    "builder": f"{getpass.getuser()}@{platform.node()}",
    "python": sys.version,
    "source_root": ROOT,

After:

    info = {
        "name": "kathavan-api",
        "version": version,
    }

### 2. Sorted the file list

    return sorted(found)

### 3. Standardized archive metadata

    info.uid = 0
    info.gid = 0
    info.uname = ""
    info.gname = ""
    info.mtime = 0
    info.mode = 0o755 if executable else 0o644

### 4. Fixed the gzip timestamp

    with gzip.GzipFile(
        filename="",
        fileobj=raw,
        mode="wb",
        mtime=0
    ) as gz:

## Build verification

The first two builds gave different SHA-256 fingerprints from the same source. After the changes, three consecutive builds gave the same one:

    c50a440e6cd643f252ecc1280187ce8e0d778c1826b23e8b133efe29811daaae
