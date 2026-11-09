import csv
import sys

from time_reading import score_for_error, time_diff_minutes


def read_rows(path):
    rows = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            rows[row["ID"]] = row["time"]
    return rows


def main():
    labels_path = sys.argv[1]
    preds_path = sys.argv[2]
    labels = read_rows(labels_path)
    preds = read_rows(preds_path)
    total = 0.0
    count = 0
    for name, true in labels.items():
        if name not in preds:
            print(f"{name}: missing prediction")
            continue
        diff = time_diff_minutes(true, preds[name])
        score = score_for_error(diff)
        total += score
        count += 1
        print(f"{name}: {true} -> {preds[name]} diff {diff} score {score}")
    print(f"average {total / count:.4f} over {count} images")


main()
