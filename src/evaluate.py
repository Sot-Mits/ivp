import argparse
import csv

from time_reading import score_for_error, time_diff_minutes


def read_rows(path):
    rows = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            rows[row["ID"]] = row["time"]
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("labels")
    parser.add_argument("preds")
    parser.add_argument("-o", "--out", help="csv with per-image errors")
    args = parser.parse_args()
    labels = read_rows(args.labels)
    preds = read_rows(args.preds)
    total = 0.0
    count = 0
    rows = []
    for name, true in labels.items():
        if name not in preds:
            print(f"{name}: missing prediction")
            continue
        diff = time_diff_minutes(true, preds[name])
        score = score_for_error(diff)
        total += score
        count += 1
        rows.append((name, true, preds[name], diff, score))
        print(f"{name}: {true} -> {preds[name]} diff {diff} score {score}")
    if count == 0:
        print("no predictions matched, run the pipeline on the train set first")
        return
    print(f"average {total / count:.4f} over {count} images")
    rows.sort(key=lambda row: row[3], reverse=True)
    print("worst images")
    for name, true, pred, diff, score in rows[:10]:
        print(f"{name}: {true} -> {pred} diff {diff}")
    buckets = {"+-2": 0, "3-10": 0, "11-30": 0, ">30": 0}
    for row in rows:
        diff = row[3]
        if diff <= 2:
            buckets["+-2"] += 1
        elif diff <= 10:
            buckets["3-10"] += 1
        elif diff <= 30:
            buckets["11-30"] += 1
        else:
            buckets[">30"] += 1
    print("error histogram")
    for name, n in buckets.items():
        print(f"{name} min: {n}")
    if args.out:
        with open(args.out, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "true", "pred", "diff", "score"])
            writer.writerows(rows)


main()
