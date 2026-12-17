# Assignment 1 — Cleaning and Validation Log

The generator creates controlled synthetic data. `outputs/generator_validation.json` records checks run on the generated JSON files before MongoDB import.

| Check | Rule | Evidence |
|---|---|---|
| Duplicate IDs | One unique customer_id, product_id and order_id per entity | See generator_validation.json |
| Required fields | IDs, order date, status, channel and items present | See generator_validation.json |
| Numeric ranges | Positive product prices and quantities; positive line prices | See generator_validation.json |
| Allowed domains | Documented status, segment, category and channel values | See generator_validation.json |
| Valid dates | ISO-8601 date/time values | See generator_validation.json |
| Customer/product references | Every order customer and line product exists | See generator_validation.json |
| Order total | Stored total reconciles to sum of line extensions | See generator_validation.json |

## Cleaning policy

The generated source is retained as the reproducible base. If manual edits or imports introduce errors, retain the original files, record the precise rule and correction, then rerun validation. Do not invent cleaning operations. If all checks pass, state that no correction was necessary.

## MongoDB execution evidence to complete

- Execution date/time: **fill after running mongosh**
- MongoDB version: **fill after running mongosh**
- Imported document counts: **fill after running mongoimport**
- MongoDB validation outputs/screenshots: **save under outputs/screenshots/**

## Generator check results

The reproducible Python generator was executed while building this package. See [generator_validation.json](../outputs/generator_validation.json) for actual counts and checks. MongoDB-side checks still need to be run in mongosh after import.
