# References

## Papers

1. Haines CS, Lima MD, Li N, Spinks GM, Foroughi J, Madden JDW, et al. (2014). Artificial muscles from fishing line and sewing thread. *Science* 343(6173): 868–872. [doi:10.1126/science.1246906](https://doi.org/10.1126/science.1246906)
2. Chou C-P, Hannaford B (1996). Measurement and modeling of McKibben pneumatic artificial muscles. *IEEE Transactions on Robotics and Automation* 12(1). [doi:10.1109/70.481753](https://doi.org/10.1109/70.481753). The numbers in this repo come from the authors' manuscript on [DTIC](https://apps.dtic.mil/sti/pdfs/ADA299458.pdf), which may differ slightly from the published version.
3. Matharu PS, Song Y, Gandhi U, Tadesse Y (2024). Fabrication and characterization of graphene–mesoporous carbon–nickel–poly(vinyl alcohol)-coated mandrel-coiled TCP artificial muscle. *Biomimetics* 9(8): 458. [doi:10.3390/biomimetics9080458](https://doi.org/10.3390/biomimetics9080458) ([full text on PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11351770))
4. Tavkari D, Davidson P (2023). Thermo-mechanical characterization of Joule heated twisted-coiled actuators. arXiv preprint, not peer reviewed. [arXiv:2308.06234](https://arxiv.org/pdf/2308.06234)

Further reading, not used for any number here: Mirvakili SM, Hunter IW (2018). Artificial muscles: mechanisms, applications, and challenges. *Advanced Materials* 30: 1704407. [doi:10.1002/adma.201704407](https://doi.org/10.1002/adma.201704407)

## Data sheets and pages

- Dynalloy, [Flexinol technical data](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf) (wire resistance, pull force, current, cooling times, cycle life)
- Images SI, [Flexinol wire properties and prices](https://imagesco.com/nitinol/wire.html)
- Adafruit, [MOSFET Driver guide](https://learn.adafruit.com/adafruit-mosfet-driver)

## Citation check

Three passes per paper: P1 existence (title, authors, venue, year, DOI), P2 the claim I use is in the source with that meaning, P3 it's the right paper and not a neighbour.

**Limit:** Crossref and doi.org were blocked from my environment, so I confirmed each DOI through other indexes (listed below) rather than by resolving it. Please click each DOI once.

| Cite | P1 | P2 | P3 | Evidence |
|---|---|---|---|---|
| Haines 2014 | Pass | Pass | Pass | Title, authors, *Science* 343(6173):868–872 from the [University of Wollongong repository](https://ro.uow.edu.au/aiimpapers/1012); DOI 10.1126/science.1246906 from the reference list of [Biomimetics 2023, ref. 14](https://pmc.ncbi.nlm.nih.gov/articles/PMC10296719). Abstract: "coiled muscles that can contract by 49%". The ~1% efficiency is as reported by Matharu 2024, not read in Haines itself. Distinct from the authors' later yarn-muscle papers |
| Chou & Hannaford 1996 | Pass | Pass, with caveat | Pass | Title, authors, journal, vol. 12, issue 1, year and DOI from [Soft Robotics Toolkit](https://softroboticstoolkit.com/publications/measurement-and-modeling-mckibben-pneumatic-artificial-muscles). Claims read in the [DTIC manuscript](https://apps.dtic.mil/sti/pdfs/ADA299458.pdf): "The maximum tension is 110 N at 1.1 L0 and 5 bar"; "tension rising time (0 to 90%) is 30 ms"; "theoretical maximum energy efficiency ... about 0.32 to 0.49". Caveat: manuscript, not the typeset article. Not to be confused with the authors' 1994 conference paper on the same muscles |
| Matharu 2024 | Pass | Pass | Pass | Read in full on [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11351770). Table 1 lists SMA wire "4–8%" stroke and TCP builds at 17–53%; text says Haines "demonstrated an efficiency of approximately 1%". This is a primary paper with a comparison table, not a review |
| Tavkari & Davidson 2023 | Pass | Pass | Pass | Read on [arXiv](https://arxiv.org/pdf/2308.06234): annealing "at 165 °C for 3 hours", repeated three times; "0.1 A to 0.6 A at a voltage of 5V can heat the actuators to about 100–120 °C". Preprint with no journal version found |
| Mirvakili & Hunter 2018 | Pass | n/a | Pass | Metadata from [NASA ADS](https://ui.adsabs.harvard.edu/abs/2018AdM....3004407M). Listed as further reading only; I didn't read the full text, so it supports no claim here |
