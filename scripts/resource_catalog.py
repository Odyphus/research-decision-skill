#!/usr/bin/env python3
"""Validate resource-catalog structure and provenance; does not verify real availability."""
from __future__ import annotations

import argparse
from datetime import date
import json
import math
from pathlib import Path
import re


def exact(value, keys, where):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f'{where}: expected fields {sorted(keys)}')


def nonempty(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{where}: expected a nonempty string')


def valid_date(value, where):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(f'{where}: expected YYYY-MM-DD')
    date.fromisoformat(value)


def validate(value: object) -> dict:
    exact(value, ('schema_version', 'is_example', 'resources'), 'catalog')
    if type(value['schema_version']) is not int or value['schema_version'] != 1:
        raise ValueError('schema_version must be 1')
    if type(value['is_example']) is not bool or not isinstance(value['resources'], list):
        raise ValueError('is_example must be boolean and resources must be an array')
    seen = set()
    unknown_price, unknown_access = [], []
    for entry in value['resources']:
        exact(entry, ('id', 'name', 'kind', 'capabilities', 'limitations', 'sample_requirements',
                      'access', 'price', 'lead_time_days', 'provenance'), 'resource')
        for field in ('id', 'name'):
            nonempty(entry[field], field)
        rid = entry['id']
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', rid) or rid in seen:
            raise ValueError(f'Invalid or duplicate resource id: {rid}')
        seen.add(rid)
        if entry['kind'] not in ('instrument', 'computation', 'dataset', 'service', 'other'):
            raise ValueError(f'{rid}: invalid kind')
        for field in ('capabilities', 'limitations', 'sample_requirements'):
            items = entry[field]
            if not isinstance(items, list):
                raise ValueError(f'{rid}.{field}: expected an array')
            for item in items:
                nonempty(item, f'{rid}.{field}')
        access = entry['access']
        if access not in ('unknown', 'listed', 'user_reported', 'confirmed', 'unavailable'):
            raise ValueError(f'{rid}: invalid access status')
        provenance = entry['provenance']
        exact(provenance, ('source', 'checked_on'), f'{rid}.provenance')
        if provenance['source'] is not None:
            nonempty(provenance['source'], f'{rid}.provenance.source')
        if provenance['checked_on'] is not None:
            valid_date(provenance['checked_on'], f'{rid}.provenance.checked_on')
        if access != 'unknown' and not provenance['source']:
            raise ValueError(f'{rid}: an access claim needs a source')
        if access in ('listed', 'confirmed') and not provenance['checked_on']:
            raise ValueError(f'{rid}: listed/confirmed access needs a check date')
        if access in ('unknown', 'listed'):
            unknown_access.append(rid)
        price = entry['price']
        if price is None:
            unknown_price.append(rid)
        else:
            exact(price, ('amount', 'currency', 'unit', 'source', 'checked_on'), f'{rid}.price')
            amount = price['amount']
            if type(amount) not in (int, float) or not math.isfinite(amount) or amount < 0:
                raise ValueError(f'{rid}: price amount must be finite and nonnegative')
            if not isinstance(price['currency'], str) or not re.fullmatch(r'[A-Z]{3}', price['currency']):
                raise ValueError(f'{rid}: currency must be a three-letter code')
            for field in ('unit', 'source'):
                nonempty(price[field], f'{rid}.price.{field}')
            valid_date(price['checked_on'], f'{rid}.price.checked_on')
        lead = entry['lead_time_days']
        if lead is not None and (type(lead) is not int or lead < 0):
            raise ValueError(f'{rid}: lead_time_days must be null or a nonnegative integer')
        if lead is not None and (not provenance['source'] or not provenance['checked_on']):
            raise ValueError(f'{rid}: a lead-time estimate needs a source and check date')
    return {'valid': True, 'is_example': value['is_example'], 'resource_count': len(seen),
            'unknown_price_ids': unknown_price, 'unconfirmed_access_ids': unknown_access,
            'verification': 'structure_only_not_availability_or_scientific_suitability'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog', type=Path)
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.catalog.read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f'Invalid catalog: {exc}\n')
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
