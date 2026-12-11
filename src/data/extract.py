#!/usr/bin/env python3
import argparse
import zipfile
from pathlib import Path
from tqdm import tqdm



def extract_file(zip_path: Path, out_dir: Path, bar: tqdm) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            zf.extract(info, out_dir)
            bar.update(info.file_size)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    args = ap.parse_args()

    zips = sorted(args.src.rglob("*.zip"))
    if not zips:
        raise SystemExit(f"No zip files found under {args.src}")

    # Plan the work first: (zip, target folder), skipping already-finished ones
    jobs = []
    for z in zips:
        target = z.with_suffix("")
        jobs.append((z, target))

    # Total uncompressed size so the bar is accurate across all zips
    total = 0
    for z, _ in jobs:
        with zipfile.ZipFile(z) as zf:
            total += sum(i.file_size for i in zf.infolist())

    print(f"{len(zips)} zips found, {len(jobs)} to extract")
    with tqdm(total=total, unit="B", unit_scale=True, unit_divisor=1024,
              desc="Extracting") as bar:
        for z, target in jobs:
            bar.set_postfix_str(z.name)
            try:
                extract_file(z, target, bar)
                z.unlink(missing_ok=True)
            except zipfile.BadZipFile:
                tqdm.write(f"[skip] corrupt zip: {z}")


if __name__ == "__main__":
    main()