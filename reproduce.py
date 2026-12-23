"""Isolated runners for the manuscript analyses. Run from any directory."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCES = ('run.py', 'validate_inputs.py', 'check.py', 'report.py', 'tables.py',
           'verify_article.py', 'inputs.csv')
FROZEN = ('predictions.csv', 'probabilities.csv', 'splits.csv', 'tuning.csv')


def check_release():
    for line in (ROOT / 'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        expected, name = line.split('  ', 1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise SystemExit('File differs from released evidence: ' + name)
    print('PASS: archived evidence checksums', flush=True)


def launch(folder, script):
    subprocess.run([sys.executable, script], cwd=folder, check=True)


def stage_data(folder, source):
    target = folder / 'data'
    target.mkdir()
    with (ROOT / 'inputs.csv').open() as f:
        stocks = [r['stock'] for r in csv.DictReader(f)]
    for stock in stocks:
        for suffix in ('.json', '_26.json'):
            path = source / (stock + suffix)
            if not path.is_file():
                raise SystemExit('Missing input: ' + str(path))
            shutil.copyfile(path, target / path.name)
    result = subprocess.run([sys.executable, 'validate_inputs.py'], cwd=folder,
                            stdout=subprocess.PIPE, text=True, check=True)
    print(result.stdout, flush=True)
    if sum(line.endswith(' MATCH') for line in result.stdout.splitlines()) != len(stocks):
        raise SystemExit('Input hashes differ. Training stopped before comparison.')


def compare(folder):
    import pandas as pd
    for ref in sorted((ROOT / 'output').glob('*.csv')):
        actual = folder / 'output' / ref.name
        pd.testing.assert_frame_equal(pd.read_csv(ref), pd.read_csv(actual),
                                      check_exact=False, rtol=1e-7, atol=1e-9, obj=ref.name)
    for ref in (ROOT / 'output').glob('tables/*.csv'):
        if ref.read_text() != (folder / 'output' / 'tables' / ref.name).read_text():
            raise SystemExit('Table mismatch: ' + ref.name)
    for name in ("front", "times", "reliability"):
        assert (folder / "output" / (name + ".png")).read_bytes().startswith(b"\x89PNG")
    print('PASS: all rolling CSVs and rounded tables agree with the release.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['verify', 'rebuild', 'train'])
    parser.add_argument('--data', type=Path, default=ROOT / 'data')
    args = parser.parse_args()
    if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
        parser.error('Run without optimization so assertions remain active.')
    for library in ['OMP', 'OPENBLAS', 'MKL', 'NUMBA']:
        os.environ[library + '_NUM_THREADS'] = '1'
    os.environ['MPLBACKEND'] = 'Agg'
    check_release()
    work = ROOT / 'runs'
    work.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=work, prefix=args.mode + '-'))
    print('Working directory:', folder.relative_to(ROOT), flush=True)
    for name in SOURCES:
        shutil.copyfile(ROOT / name, folder / name)
    shutil.copytree(ROOT / 'original_TLKM', folder / 'original_TLKM')
    launch(folder, 'original_TLKM/audit.py')
    out = folder / 'output'
    if args.mode == 'verify':
        shutil.copytree(ROOT / 'output', out)
    else:
        out.mkdir()
        if args.mode == 'train':
            stage_data(folder, args.data.resolve())
            launch(folder, 'run.py')
        else:
            for name in FROZEN:
                shutil.copyfile(ROOT / 'output' / name, out / name)
        launch(folder, 'report.py')
        launch(folder, 'tables.py')
    launch(folder, 'check.py')
    launch(folder, 'verify_article.py')
    if args.mode != 'verify':
        compare(folder)


if __name__ == '__main__':
    main()

