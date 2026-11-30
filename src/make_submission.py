import argparse
import csv
import json

from utils import validate_time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", help="json file with filename to time")
    parser.add_argument("-o", "--out", default="submission.csv")
    args = parser.parse_args()
    with open(args.predictions) as f:
        preds = json.load(f)
    rows = []
    for name in sorted(preds):
        validate_time(preds[name])
        rows.append((name, preds[name]))
    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "time"])
        writer.writerows(rows)


main()
