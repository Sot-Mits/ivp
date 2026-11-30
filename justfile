default:
    @just --list

venv:
    uv venv --allow-existing
    uv pip install --python .venv/bin/python -r requirements.txt

setup: venv

download-data:
    mkdir -p data/train data/test
    .venv/bin/kaggle competitions download -c ivp-2026 -p data
    unzip -o data/ivp-2026.zip -d data
    find data/train -mindepth 2 -name '*.jpg' -exec mv -t data/train {} +
    find data/test -mindepth 2 -name '*.jpg' -exec mv -t data/test {} +
    find data/train data/test -mindepth 1 -type d -empty -delete

test:
    .venv/bin/python3 -m compileall -q src tests
    .venv/bin/python3 tests/test_evaluate.py
    .venv/bin/python3 tests/test_time_reading.py
    .venv/bin/python3 tests/test_rotation.py
    .venv/bin/python3 tests/test_hand_detection.py
    .venv/bin/python3 tests/test_lighting.py
    .venv/bin/python3 tests/test_pipeline.py
    .venv/bin/python3 tests/test_submission.py

latex:
    cd report && pdflatex -interaction=nonstopmode groupX.tex && bibtex groupX && pdflatex -interaction=nonstopmode groupX.tex && pdflatex -interaction=nonstopmode groupX.tex

run dir out="submission.csv":
    .venv/bin/python3 src/main.py {{ dir }} -o {{ out }}

evaluate:
    .venv/bin/python3 src/evaluate.py data/train.csv submission.csv

score:
    .venv/bin/python3 src/main.py data/train -o /tmp/train_preds.csv --cache /tmp/train_cache
    .venv/bin/python3 src/evaluate.py data/train.csv /tmp/train_preds.csv

submit:
    .venv/bin/python3 src/make_submission.py predictions.json -o submission.csv

docker-build:
    docker build -t ivp2026 .
