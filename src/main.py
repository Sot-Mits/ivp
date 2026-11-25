import argparse
import csv
import json
import os
import time

import utils
from pipeline import read_time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("images", help="folder with images")
    parser.add_argument("-o", "--out", default="submission.csv", help="output csv")
    parser.add_argument("-v", "--verbose", action="store_true", help="per image timing")
    parser.add_argument("--cache", help="folder for per image results, skip cached")
    args = parser.parse_args()
    rows = []
    for name in sorted(os.listdir(args.images)):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        cache_path = None
        if args.cache:
            cache_path = os.path.join(args.cache, name + ".json")
        if cache_path and os.path.exists(cache_path):
            with open(cache_path) as f:
                pred = json.load(f)["time"]
        else:
            started = time.perf_counter()
            pred = read_time(os.path.join(args.images, name))
            if args.verbose:
                print(f"{name} {pred} {time.perf_counter() - started:.2f}s")
            if cache_path:
                utils.ensure_dir(args.cache)
                with open(cache_path, "w") as f:
                    json.dump({"time": pred}, f)
        rows.append((name, pred))
        print(name, pred)
    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "time"])
        writer.writerows(rows)


main()
