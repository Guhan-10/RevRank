# Coverage plan (Stage 2.3)

The plan targets 44 models across 6 segments, at about 3 variants each: about 132 rows against the gate of 100 rows with 15 or more per segment. The spare rows absorb models that turn out to be discontinued, or rows that fail the accuracy check.

The model list is a starting point drawn from India's usual best-sellers, not a sourced ranking. Before data entry (week 5), check each model against the latest monthly sales figures, and confirm it's still on sale. Swap in any best-seller that's missing.

## Variants to pick per model

For each model take about 3 variants: the entry variant, the best-selling middle variant and the top variant. Where a model comes in more than one fuel or gearbox, make one of the three the other fuel (CNG, diesel, hybrid) or the automatic. That way the fuel-type mix below happens naturally.

## Target list

| Segment | Models | Planned rows | Fuels to cover |
|---|---|---|---|
| Hatchback | Maruti Swift, Maruti Baleno, Maruti Wagon R, Hyundai Grand i10 Nios, Hyundai i20, Tata Tiago, Tata Altroz, Toyota Glanza | 24 | Petrol, CNG |
| Sedan | Maruti Dzire, Honda Amaze, Hyundai Aura, Honda City, Hyundai Verna, Skoda Slavia, Volkswagen Virtus | 21 | Petrol, CNG, Hybrid (City e:HEV) |
| Compact SUV | Tata Nexon, Tata Punch, Maruti Brezza, Maruti Fronx, Hyundai Venue, Kia Sonet, Mahindra XUV 3XO, Skoda Kylaq | 24 | Petrol, Diesel, CNG |
| SUV | Hyundai Creta, Maruti Grand Vitara, Kia Seltos, Mahindra Scorpio-N, Mahindra XUV700, Mahindra Thar Roxx, Tata Harrier, Toyota Fortuner | 24 | Petrol, Diesel, Hybrid (Grand Vitara) |
| MUV | Maruti Ertiga, Maruti XL6, Kia Carens, Toyota Innova Hycross, Renault Triber, Toyota Rumion | 18 | Petrol, Diesel, CNG, Hybrid (Hycross) |
| EV | Tata Nexon EV, Tata Punch EV, Tata Tiago EV, MG Windsor EV, MG Comet EV, Mahindra BE 6, Hyundai Creta Electric | 21 | Electric |
| **Total** | **44 models** | **132** | |

## Checking coverage

Run the report on the catalogue CSV at any point during data entry:

```bash
python -m catalog.coverage path/to/catalog.csv
```

It prints rows per segment, split by fuel type, and marks every segment under 15. It also lists rejected rows with their line numbers, so they can be fixed at the source.
