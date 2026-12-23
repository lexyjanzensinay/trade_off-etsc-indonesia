"""Check the private input snapshot locally before training."""
import csv
import hashlib

from run import load


def main():
    with open('inputs.csv', encoding='utf8') as manifest:
        for row in csv.DictReader(manifest):
            stock = row['stock']
            frame = load(stock)
            payload = frame.to_csv(lineterminator='\n', float_format='%.12g')
            digest = hashlib.sha256(payload.encode()).hexdigest()
            if len(frame) != int(row['rows']) or digest != row['sha256']:
                raise SystemExit('Input differs from the study snapshot: ' + stock)
            print(stock, len(frame), 'MATCH')


if __name__ == '__main__':
    main()
