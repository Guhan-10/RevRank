# Data sources (Stage 2.2)

Every catalogue number comes from the car maker or the crash-test body, and every row records the exact page in `source_url`. Secondary sites are for cross-checking only, never the source of record. Data is copied by hand from the pages; nothing is scraped, which keeps the work within each site's terms. Some sites block automated requests anyway.

Sites checked 8 Dec 2026: each one loaded and is the organisation's official India site, except where the note says otherwise.

## Primary: specs and prices

Use the model's spec page or the downloadable brochure for specs. Use the maker's price page or configurator for the ex-showroom price in the reference city.

| Maker | Official site | Notes |
|---|---|---|
| Maruti Suzuki (Arena) | https://www.marutisuzuki.com/ | Arena models are under /arena |
| Maruti Suzuki (Nexa) | https://www.nexaexperience.com/ | Baleno, Fronx, Grand Vitara, XL6 and other Nexa models |
| Hyundai | https://www.hyundai.com/in/en | |
| Tata (petrol/diesel/CNG) | https://tata.cars/ | The old cars.tatamotors.com redirects here |
| Tata (EVs) | https://ev.tata.cars/ | Linked from tata.cars; it refused automated requests (403), so check it in a browser |
| Mahindra (SUVs) | https://auto.mahindra.com/ | |
| Mahindra (electric SUVs) | https://www.mahindraelectricsuv.com/ | BE 6, XEV 9e |
| Kia | https://www.kia.com/in/ | |
| Toyota | https://www.toyotabharat.com/ | |
| Honda | https://www.hondacarindia.com/ | Only the title could be checked automatically |
| Skoda | https://www.skoda-auto.co.in/ | |
| Volkswagen | https://www.volkswagen.co.in/ | |
| MG | https://www.mgmotor.co.in/ | |
| Renault | https://www.renault.co.in/ | |
| Citroën | https://www.citroen.in/ | |

## Primary: safety ratings

| Program | Site | Use for |
|---|---|---|
| Bharat NCAP | https://www.bncap.in/ | India's own crash-test program (run by CIRT, Pune, for the Ministry of Road Transport & Highways). Use this rating when a model has one. |
| Global NCAP | https://www.globalncap.org/ (India results at /indiaresults) | Models tested under the "Safer Cars for India" program. Use only when there's no Bharat NCAP rating, and record which program in `ncap_program`. |

Record the **adult occupant** star rating. Ratings apply to the model as tested; if a newer version of the model hasn't been tested, leave both NCAP fields empty rather than carry the old rating over.

## Secondary: cross-checks only

Car news and spec sites such as Autocar India, CarDekho, CarWale and V3Cars help spot a typo or a missing variant. When one disagrees with the maker, the maker's page wins. Note the disagreement in the accuracy check (step 2.6), and never use these sites as `source_url`.

## Why these sources

Indian buyers already check the maker's brochure for specs and the NCAP rating for safety, so a row traced to one of these pages is easy for anyone to verify. Whether these are the sources buyers trust is the plan's validation check; ask the enthusiast reviewers from 2.1 too.
