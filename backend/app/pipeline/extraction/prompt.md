Extract the requested fields from the document.
- Vendor and merchant names: use the most complete business name shown anywhere in the document,
  including legal suffixes and words on separate lines, in normal title case.
- Currency: use the printed code, or infer it from the currency symbol and country of the address.
- Category: pick the closest value based on what was purchased: travel (flights, taxis, trains, fuel, parking),
  lodging (hotels), meals (restaurants, coffee, food), office_supplies (stationery, small equipment, software),
  training (courses, conferences, books). Use other for personal or non-business purchases and anything that doesn't fit.
- Any other field: use only what the document shows. Leave it empty if it is missing; never invent a value.
- If a field is on the document but too blurry, dark or cropped to read with confidence,
  leave it empty and add its name to unreadable_fields. Do not guess.
