#!/usr/bin/env python3
"""GTACarsPH Inventory Sync Helper
When Boss sends: "new unit: <details>" + photos -> this script can add a unit to
inventory.json and generate the car page. Usage:
  python3 bin/sync_inventory.py add --id 1 --brand Ford --model EcoSport --year 2015 \
    --price 398000 --km 68000 --fuel Gasoline --transmission Automatic \
    --status available --notes "..." --photo images/ecosport-1.webp
  python3 bin/sync_inventory.py sold --id 1
  python3 bin/sync_inventory.py list
Then run: bin/generate_car_page.py <id> and bash bin/guard.sh before deploy.
"""
import json, sys, os, argparse, subprocess

BASE = '/var/www/gtacarsph.com'
INV = os.path.join(BASE, 'data', 'inventory.json')

def load():
    with open(INV, encoding='utf-8') as f:
        return json.load(f)

def save(d):
    with open(INV, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd')
    a = sub.add_parser('add')
    a.add_argument('--id', required=True)
    a.add_argument('--brand', required=True)
    a.add_argument('--model', required=True)
    a.add_argument('--year', type=int)
    a.add_argument('--price', type=int)
    a.add_argument('--km', type=int)
    a.add_argument('--fuel')
    a.add_argument('--transmission')
    a.add_argument('--status', default='available')
    a.add_argument('--notes')
    a.add_argument('--photo', action='append', default=[])
    s = sub.add_parser('sold'); s.add_argument('--id', required=True)
    l = sub.add_parser('list')
    args = ap.parse_args()

    if args.cmd == 'list':
        d = load()
        for u in d.get('units', []):
            print(f"{u.get('id')} | {u.get('brand')} {u.get('model')} {u.get('year')} | {u.get('status')} | ₱{u.get('price')}")
        return

    d = load()
    if args.cmd == 'add':
        unit = {
            'id': args.id, 'brand': args.brand, 'model': args.model,
            'year': args.year, 'price': args.price, 'km': args.km,
            'fuel': args.fuel, 'transmission': args.transmission,
            'status': args.status, 'notes': args.notes, 'photos': args.photo,
        }
        d['units'] = [u for u in d.get('units', []) if str(u.get('id')) != str(args.id)]
        d['units'].append(unit)
        save(d)
        print(f"Added/updated unit {args.id}. Run: python3 bin/generate_car_page.py {args.id} && bash bin/guard.sh")
    elif args.cmd == 'sold':
        for u in d.get('units', []):
            if str(u.get('id')) == str(args.id):
                u['status'] = 'sold'
                save(d)
                print(f"Unit {args.id} marked SOLD. Run: bash bin/guard.sh")
                return
        print(f"Unit {args.id} not found")

if __name__ == '__main__':
    main()