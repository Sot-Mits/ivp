import argparse
import csv
import os

from pipeline import read_time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("images", help="folder with images")
    parser.add_argument("-o", "--out", default="submission.csv", help="output csv")
    args = parser.parse_args()
    rows = []
    for name in sorted(os.listdir(args.images)):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        path = os.path.join(args.images, name)
        rows.append((name, read_time(path)))
        print(name, rows[-1][1])
    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "time"])
        writer.writerows(rows)


main()
