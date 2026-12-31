# Contracts

`gaps.schema.json` is the shape of the `gaps.json` this repository writes (`checks/report.py`,
`gaps()`), as [salesforce-delivery](https://github.com/csilva86/salesforce-delivery) defines it in
`schemas/v1/gaps.schema.json`. The copy here is byte for byte the product's v1; the product's CI
checks that, and `tests/test_contracts.py` checks that what this repository writes follows it.

A change to the gaps format is a new schema version in the product first (`schemas/v2`), then here.
