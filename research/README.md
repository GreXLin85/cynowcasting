# Research cards

Every source read for this project (paper, library, dataset, similar product, UI note) has a one-page card.
**To see what was chosen and why, read the [research synthesis](synthesis.md) first.** This page is only the index.

- Relevance: ★★★ used directly · ★★ alternative or comparison · ★ background. Each section shows the ★★★ cards; the rest are collapsed.
- Search: `grep -ril "<term>" research/` or the [tag index](#tag-index) at the bottom.
- New card: write it from [`_TEMPLATE.md`](_TEMPLATE.md), then run `python3 research/build_index.py`. Don't edit this file by hand.

## Papers (64)

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★★ | [Optical flow models as an open benchmark for radar-based…](papers/ayzel-2019-rainymotion.md) | 2019 | An open-source optical flow benchmark: the Sparse group (Shi–Tomasi corners +… |
| ★★★ | [RainNet v1.0: a convolutional neural network for radar-based…](papers/ayzel-2020-rainnet.md) | 2020 | A U-Net/SegNet-style CNN (31.4M parameters): 4 frames (t-15..t, 5 min) → t+5 min; it… |
| ★★★ | [The Sensitivity of Single Polarization Weather Radar Beam Blockage…](papers/bech-2003-beam-blockage.md) | 2003 | Bech, Codina, Lorente, Bebbington; J. Atmos. Oceanic Technol. 20, 845–855. The Vallirana… |
| ★★★ | [STEPS: A probabilistic precipitation forecasting scheme which merges…](papers/bowler-2006-steps.md) | 2006 | An ensemble-based probabilistic precipitation forecast that blends an extrapolation… |
| ★★★ | [Use of Specific Attenuation for Rainfall Measurement at X-Band Radar…](papers/diederich-2015-specific-attenuation.md) | 2015 | Diederich, Ryzhkov, Simmer, Zhang; J. Hydrometeor. 16, 487–502 (Part I) and 503–516 (Part… |
| ★★★ | [Verification of Nowcasts from the WWRP Sydney 2000 Forecast…](papers/ebert-2004-sydney-fdp-verification.md) | 2004 | Verification of 9 nowcast systems (S-PROG, TITAN, Gandolf, Auto-Nowcaster, CARDS, Nimrod,… |
| ★★★ | [The effect of flow and orography on the spatial distribution of the…](papers/foresti-2014-orography-predictability.md) | 2014 | Eastern Victoria (Australia) radar composite (500×500 km, 2 km, 10 min, Feb 2011–Oct… |
| ★★★ | [Ground clutter characterization and elimination in mountainous terrain](papers/gabella-2002-clutter.md) | 2002 | Proc. ERAD 2002 ("Use of radar observations in hydrological and NWP models", Copernicus,… |
| ★★★ | [Scale-Dependence of the Predictability of Precipitation from…](papers/germann-2002-scale-predictability.md) | 2002 | The "lifetime" of radar patterns in Eulerian and Lagrangian space (the decay of… |
| ★★★ | [Scale Dependence of the Predictability of Precipitation from…](papers/germann-2004-probability-forecasts.md) | 2004 | The persistence of radar patterns is turned into probabilistic forecasts with four… |
| ★★★ | [Weather Radar in Complex Orography](papers/germann-2022-radar-complex-orography.md) | 2022 | A review based on MeteoSwiss experience: site selection, clutter, beam shielding, VPR,… |
| ★★★ | [Spatial and Temporal Evaluation of Radar Rainfall Nowcasting…](papers/imhoff-2020-nowcast-evaluation.md) | 2020 | Netherlands, 12 lowland catchments (6.5–957 km²), 4 event durations, 1533 events:… |
| ★★★ | [Quality-based compositing of weather radar derived precipitation](papers/jurczyk-2020-qi-compositing.md) | 2020 | Meteorol. Appl. 27 (online June 2019). Compares techniques that use the QI map as the… |
| ★★★ | [Probability calibration for precipitation nowcasting](papers/kurki-2025-probability-calibration.md) | 2025 | Standard ECE misses miscalibration in ordered classes such as rain thresholds → proposes… |
| ★★★ | [Calibration of Reflectivity Observations from the Weather Radar…](papers/loulli-2024-cyprus-radar-calibration.md) | 2024 | The two X-band dual-pol radars of the Cyprus Department of Meteorology (Rizoelia/Larnaca… |
| ★★★ | [Calibration of Two X-Band Ground Radars Against GPM DPR Ku-Band](papers/loulli-2025-xband-gpm-calibration.md) | 2025 | LCA (Rizoelia) and PFO (Nata), October 2017–May 2023; volume matching thresholds and data… |
| ★★★ | [Can Lagrangian Extrapolation of Radar Fields Be Used for…](papers/mandapaka-2012-alpine-orography.md) | 2012 | MAPLE is tested over complex Alpine orography for lead times of 5 min – 5 h, on 20 summer… |
| ★★★ | [The distribution of raindrops with size](papers/marshall-1948-dsd.md) | 1948 | J. Meteor. 5, 165–166. Exponential form of the raindrop size distribution N(D) =… |
| ★★★ | [Pysteps: an open-source Python library for probabilistic…](papers/pulkkinen-2019-pysteps.md) | 2019 | A modular open-source nowcasting library: optical flow (Lucas–Kanade, VET, DARTS),… |
| ★★★ | [Skilful precipitation nowcasting using deep generative models of radar](papers/ravuri-2021-dgmr.md) | 2021 | Conditional GAN (generator + spatial/temporal discriminator): 4 radar frames (20 min) in… |
| ★★★ | [An Investigation of the Short-Term Predictability of Precipitation…](papers/ruzanski-2012-xband-predictability.md) | 2012 | Eulerian/Lagrangian lifetime is measured at microalpha (0.2–2 km) to mesobeta (20–200 km)… |
| ★★★ | [A Dynamic and Spatial Scaling Approach to Advection Forecasting…](papers/seed-2003-sprog.md) | 2003 | Rain fields scale both spatially and dynamically: the lifetime of a feature depends on… |
| ★★★ | [Formulation and evaluation of a scale decomposition-based stochastic…](papers/seed-2013-steps.md) | 2013 | The Bowler et al. (2006) formulation is revised for performance on large domains,… |
| ★★★ | [Quality index scheme for quantitative uncertainty characterization of…](papers/szturc-2011-quality-index.md) | 2011 | Meteorol. Appl. 18, 407–420 (online 2010). A pixel-based quality index for radar… |
| ★★★ | [The Rain Profiling Algorithm Applied to Polarimetric Weather Radar…](papers/testud-2000-zphi.md) | 2000 | Testud, Le Bouar, Obligis, Ali-Mehenni; J. Atmos. Oceanic Technol. 17(3), 332–356. Brings… |
| ★★★ | [Nowcast verification metrics – categorical (POD/FAR/CSI/ETS), FSS,…](papers/verification-metrics.md) | 2008 | Grid verification: contingency scores (POD, FAR, CSI, ETS, frequency BIAS) at the 0.1 / 1… |

<details>
<summary>Other 38 cards (★★ and ★)</summary>

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★ | [Machine Learning for Precipitation Nowcasting from Radar Images](papers/agrawal-2019-unet.md) | 2019 | Frames nowcasting as classification: 4 classes ([0,0.1), [0.1,1), [1,2.5), ≥2.5 mm/h), 1… |
| ★★ | [Development of a precipitation nowcasting algorithm based upon…](papers/bowler-2004-optical-flow.md) | 2004 | A new scheme for the Gandolf system that diagnoses the advection velocity of blocks in… |
| ★★ | [IRENE: A Convolutional GRU Ensemble Model for Radar Precipitation…](papers/camilletti-2026-irene.md) | 2026 | A multi-scale ConvGRU encoder-forecaster on the Italian Civil Protection (DPC) national… |
| ★★ | [Effects of propagation conditions on radar beam-ground interaction:…](papers/fornasiero-2005-propagation-quality.md) | 2005 | Fornasiero, Alberoni, Amorati, Ferraris, Taruffi; Advances in Geosciences 2, 201–208… |
| ★★ | [Precipitation Nowcasting with Orographic Enhanced Stacked…](papers/franch-2020-stacked-generalization.md) | 2020 | On TAASRAD19 (Trentino, Alps; >9 years, 894,916 time steps): 4 TrajGRUs (each trained for… |
| ★★ | [Winter precipitation fields in the Southeastern Mediterranean area as…](papers/gabella-2013-se-mediterranean-trmm.md) | 2013 | Atmospheric Research 119, 120–130. Range-dependent adjustment of ground radar (GR) echoes… |
| ★★ | [Predictability of Precipitation from Continental Radar Images. Part…](papers/germann-2006-limits-prediction.md) | 2006 | Over 1424 hours of North American rain, the Lagrangian persistence error is split into… |
| ★★ | [Errors inherent in the radar measurement of rainfall at attenuating…](papers/hitschfeld-1954-attenuation.md) | 1954 | J. Meteor. 11, 58–67. Errors in rain measurement at attenuating wavelengths (C/X); the… |
| ★★ | [Large-Sample Evaluation of Radar Rainfall Nowcasting for Flood Early…](papers/imhoff-2022-flood-early-warning.md) | 2022 | 659 events, 12 Dutch catchments; RM-S, RM-DR, PS-D, PS-P (20 members) + EP and "zero… |
| ★★ | [Real-time correction of weather radar data for the effects of bright…](papers/kitchen-1994-vpr-bright-band.md) | 1994 | QJRMS 120, 1231–1254 (UK Met Office). A physical scheme that corrects for bright band,… |
| ★★ | [Improved C-band radar data processing for real time control of urban…](papers/kraemer-2008-attenuation.md) | 2008 | Kraemer, S. & Verworn, H. R., 11th International Conference on Urban Drainage, Edinburgh,… |
| ★★ | [Retrievals of Horizontal Winds from Single-Doppler Clear-Air Data by…](papers/laroche-1995-vet.md) | 1995 | Compares cross-correlation and variational analysis methods for retrieving horizontal… |
| ★★ | [Latent diffusion models for generative precipitation nowcasting with…](papers/leinonen-2023-ldcast.md) | 2023 | Latent diffusion (VAE + forecaster + denoiser): 4 frames (20 min) → 20 frames (100 min),… |
| ★★ | [A Dual Neural Network Framework for Correcting X-Band Radar…](papers/loulli-2025-neural-qpe-cyprus.md) | 2025 | Stage 1: a feedforward NN maps volume-matched raw ground reflectivity + range +… |
| ★★ | [The Utility of X-Band Polarimetric Radar for Quantitative Estimates…](papers/matrosov-2005-xband-qpe.md) | 2005 | Matrosov, Kingsmill, Martner, Ralph; J. Hydrometeor. 6, 248–262. US west coast (Russian… |
| ★★ | [BALTRAD Advanced Weather Radar Networking (+ BALTRAD toolbox QI_TOTAL…](papers/michelson-2018-baltrad.md) | 2018 | Michelson, Henja, Ernes, Haase et al.; J. Open Research Software 6:12. An open-source… |
| ★★ | [Radar-based quantitative precipitation estimation over Mediterranean…](papers/morin-2007-mediterranean-qpe.md) | 2007 | Morin & Gabella, J. Geophys. Res. 112, D20108. Radar rainfall depth estimation in Israel… |
| ★★ | [NORA–Nowcasting of Orographic Rainfall by means of Analogues](papers/panziera-2011-nora.md) | 2011 | Analogue-based nowcasting, built on the idea that orographic forcing creates a strong… |
| ★★ | [Convective rain cells: Radar-derived spatiotemporal characteristics…](papers/peleg-2012-emed-rain-cells.md) | 2012 | High-resolution radar data from northern Israel (radar–gauge adjusted, 12 hydrological… |
| ★★ | [Nowcasting of Convective Rainfall Using Volumetric Radar Observations…](papers/pulkkinen-2020-anvil.md) | 2020 | ANVIL (Autoregressive Nowcasting using VIL): uses VIL, derived from volumetric radar, as… |
| ★★ | [Lagrangian Integro-Difference Equation Model for Precipitation…](papers/pulkkinen-2021-linda.md) | 2021 | Five components to overcome the limits of LP for convective rain at a 1-hour horizon: (1)… |
| ★★ | [Advection-Free Convolutional Neural Network for Convective Rainfall…](papers/ritvanen-2023-lcnn.md) | 2023 | Instead of teaching motion to the CNN: first move the fields into Lagrangian coordinates… |
| ★★ | [The CASA Nowcasting System](papers/ruzanski-2011-casa-darts.md) | 2011 | Fast nowcasting for the CASA X-band network (0.5 km, 1 min): motion via linear least… |
| ★★ | [Multi-Source Observational Evidence for Cloud Seeding Potential in…](papers/sioutas-2025-cyprus-cloud-seeding.md) | 2025 | 1991–2024 rain gauge climatology + 2021–2025 lightning climatology + LCA/PFO X-band radar… |
| ★★ | [SmaAt-UNet: Precipitation nowcasting using a small attention-UNet…](papers/trebing-2021-smaat-unet.md) | 2021 | UNet + CBAM attention + depthwise-separable conv: 4.11M parameters (~24% of the original… |
| ★★ | [Predictability of Precipitation from Continental Radar Images. Part…](papers/turner-2004-maple.md) | 2004 | Filtering out unpredictable scales lowers the RMS error; predictability is measured for… |
| ★★ | [Skilful nowcasting of extreme precipitation with NowcastNet](papers/zhang-2023-nowcastnet.md) | 2023 | A physics-informed "evolution network" (learned advection + growth/decay) + a conditional… |
| ★ | [Deep Learning for Day Forecasts from Sparse Observations (MetNet-3)](papers/andrychowicz-2023-metnet3.md) | 2023 | Radar (MRMS, last 90 min), stations (last 6 hours), GOES and the HRRR analysis state →… |
| ★ | [Deep Learning Approach Towards Precipitation Nowcasting: Evaluating…](papers/beutler-2022-regional-transfer.md) | 2022 | A TrajGRU pretrained on HKO-7 (Hong Kong) had its outer layer frozen and its two inner… |
| ★ | [Polarimetric Doppler Weather Radar: Principles and Applications (book)](papers/bringi-2001-polarimetric-radar.md) | 2001 | A Cambridge University Press book (published 2001-08-30): scattering, polarisation,… |
| ★ | [Deep learning for twelve hour precipitation forecasts (MetNet-2)](papers/espeholt-2022-metnet2.md) | 2022 | MetNet extended to 12 hours; continental US; higher skill than HRRR and HREF (abstract). |
| ★ | [Earthformer: Exploring Space-Time Transformers for Earth System…](papers/gao-2022-earthformer.md) | 2022 | A space-time transformer with cuboid attention; on SEVIR VIL, 13 frames (65 min) → 12… |
| ★ | [PreDiff: Precipitation Nowcasting with Latent Diffusion Models](papers/gao-2023-prediff.md) | 2023 | Latent diffusion (Earthformer-UNet denoiser) + guidance by "knowledge alignment" (a… |
| ★ | [CasCast: Skillful High-resolution Precipitation Nowcasting via…](papers/gong-2024-cascast.md) | 2024 | A cascade of a deterministic part (Earthformer, mesoscale) + a diffusion transformer in… |
| ★ | [Convolutional LSTM Network: A Machine Learning Approach for…](papers/shi-2015-convlstm.md) | 2015 | An encoder-forecaster that replaces the LSTM's matrix multiplications with convolutions;… |
| ★ | [Deep Learning for Precipitation Nowcasting: A Benchmark and A New…](papers/shi-2017-trajgru.md) | 2017 | TrajGRU: a ConvGRU with location-variant (learned flow) connections; the HKO-7 benchmark… |
| ★ | [MetNet: A Neural Weather Model for Precipitation Forecasting](papers/sonderby-2020-metnet.md) | 2020 | 1024x1024 km context (MRMS + 16 GOES-16 channels + static features), with a 64x64 km… |
| ★ | [DiffCast: A Unified Framework via Residual Diffusion for…](papers/yu-2024-diffcast.md) | 2024 | Adds "temporal residual diffusion" to any deterministic backbone (PhyDNet, SimVP,… |

</details>

## Libraries and models (15)

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★★ | [DeepMind DGMR TF-Hub model snapshots (UK, 256x256 & 1536x1280)](libraries/dgmr-tfhub.md) | 2021 | The official, fully trained UK weights of DeepMind's Nature 2021 DGMR model; two… |
| ★★★ | [Benchmarking machine learning models with pysteps (pysteps user guide)](libraries/pysteps-ml-benchmark-guide.md) | 2026 | Don't compare blurry (error-minimizing) ML nowcasts directly with variance-preserving… |
| ★★★ | [pysteps — I/O and data-model parts relevant to feeding a custom radar…](libraries/pysteps.md) | 2026 | pysteps 2.1.0 (PyPI, 2026-12-08), `Requires-Python >=3.11.5,<3.15`, with manylinux… |
| ★★★ | [RainNet pretrained Keras model (hydrogo/rainnet, Zenodo 3630429)](libraries/rainnet.md) | 2020 | Code: https://github.com/hydrogo/rainnet (MIT, Keras, last push 2021). Weights on Zenodo… |
| ★★★ | [wradlib — open source library for weather radar data processing](libraries/wradlib.md) | 2026 | The standard Python library for the radar QPE chain (Heistermann, Jacobi & Pfaff 2013,… |
| ★★★ | [xradar — xarray-based radar I/O and georeferencing (openradarscience)](libraries/xradar.md) | 2026 | A library that reads polar radar data as an xarray `Dataset`/`DataTree` (ODIM, GAMIC,… |

<details>
<summary>Other 9 cards (★★ and ★)</summary>

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★ | [NowcastNet code & pretrained weights (Code Ocean capsule + mirrors)](libraries/nowcastnet-weights.md) | 2023 | Original: Code Ocean capsule 3935105 (from the "Code availability" section of the Nature… |
| ★★ | [Py-ART — The Python ARM Radar Toolkit](libraries/pyart.md) | 2026 | ARM's general-purpose radar library (Helmus & Collis 2016, JORS 4:25,… |
| ★★ | [openclimatefix/skillful_nowcasting — DGMR PyTorch implementation + HF…](libraries/skillful-nowcasting.md) | 2022 | A PyTorch Lightning reimplementation of DGMR (MIT, 301★, active: last push 2026-12-07);… |
| ★★ | [SmaAt-UNet (HansBambel/SmaAt-UNet)](libraries/smaat-unet.md) | 2021 | PyTorch + Lightning, 4.1M parameters; active (last push 2026-12-11), 297★; the GitHub… |
| ★ | [Aurora: A Foundation Model for the Earth System (microsoft/aurora)](libraries/aurora.md) | 2025 | A global foundation model for atmosphere/chemistry/waves/cyclones; weights on HF under… |
| ★ | [amazon-science/earth-forecasting-transformer (Earthformer)](libraries/earthformer.md) | 2022 | Apache-2.0, 479★, last push 2023-07 (unmaintained). The README lists SEVIR/ENSO/EarthNet… |
| ★ | [LDCast (MeteoSwiss/ldcast) code and Zenodo models](libraries/ldcast.md) | 2023 | Code is Apache-2.0 (147★, last push 2023-07). The Zenodo 7780914 license is CC BY-NC-SA… |
| ★ | [OneScience-Group nowcasting model packages on Hugging Face (RainNet,…](libraries/onescience-nowcasting.md) | 2026 | `OneScience-Group/RainNet`, `/SmaAtUNet`, `/Earthformer`, `/NowcastNet_Earth` (updated… |
| ★ | [Prithvi WxC 1.0 (2.3B) weather & climate foundation model](libraries/prithvi-wxc.md) | 2024 | 2.3 billion parameters, pre-trained with masked reconstruction + forecasting on 160… |

</details>

## Datasets and sources (25)

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★★ | [Copernicus DEM GLO-30 / GLO-90 (AWS Open Data) + SRTM alternative](datasets/copernicus-dem.md) | 2021 | Copernicus GLO-30 (1 arcsec) and GLO-90 (3 arcsec) can be downloaded from AWS S3 as COG… |
| ★★★ | [Crowd-sourced weather stations: Netatmo Weathermap API, Weather…](datasets/crowd-weather-stations.md) | 2026 | Girne (Kyrenia) has no ground rain data at 10 min resolution: Northern Cyprus Meteorology… |
| ★★★ | [Cyprus Department of Meteorology – Automatic Weather Station (AWS)…](datasets/cyprus-dom-aws.md) | 2026 | Cyprus DoM publishes the latest 10 min measurements of 53 AWS in an open XML with no key:… |
| ★★★ | [Cyprus Department of Meteorology weather radar network (Rizoelia/LCA…](datasets/cyprus-dom-radars.md) | 2017 | Two X-band, dual-pol (simultaneous H+V), Doppler radars: Larnaca/Rizoelia (LCA, 34.93654N… |
| ★★★ | [GAMIC HDF5 radar volume format (ENIGMA / FROG / MURAN)](datasets/gamic-hdf5.md) | 2017 | The `LONGRANGE_*.h5` files that DoM publishes are not ODIM_H5; they use GAMIC's own HDF5… |
| ★★★ | [New data source survey (2026-12-16)](datasets/kaynak-taramasi-2026-12-16.md) | 2026 |  |
| ★★★ | [Northern Cyprus Meteorology Department (kktcmeteor.org) – Girne and…](datasets/kktc-meteor.md) | 2026 | The only official source that measures in Girne (Kyrenia) itself. The latest hourly… |
| ★★★ | [OGIMET SYNOP/METAR archive – Cyprus stations incl. 17510 Kyrenia…](datasets/ogimet-synop.md) | 2026 | OGIMET archives SYNOP/METAR reports from GTS/WIS2; 66 stations are listed for Cyprus: DoM… |
| ★★★ | [pysteps example data (pySTEPS/pysteps-data)](datasets/pysteps-data.md) | 2019 | The small radar/NWP/SAF archive used by the pysteps example scripts; GitHub repo,… |
| ★★★ | [WMO WIS2 Global Cache – Cyprus DoM radar & SYNOP feeds (cy-dom)](datasets/wis2-global-cache.md) | 2024 | Cyprus DoM publishes its radar volumes to WIS2 (metadata… |
| ★★★ | [Weather Underground amateur stations (Girne area)](datasets/wunderground-girne-pws.md) | 2026 | There is a station with a rain gauge inside Girne (Kyrenia): IKYRENIA2 (35.338 N 33.329… |

<details>
<summary>Other 14 cards (★★ and ★)</summary>

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★ | [EUMETSAT Meteosat (MSG SEVIRI / MTG FCI+LI) and SAF precipitation…](datasets/eumetsat-msg-mtg.md) | 2024 | Meteosat-12 (MTG-I1) FCI L1c has been operational since 4 December 2024, full-disc 10 min… |
| ★★ | [GPM IMERG V07 (Integrated Multi-satellitE Retrievals for GPM)](datasets/gpm-imerg.md) | 2023 | Global satellite precipitation estimate, 30 min, 0.1° (~10 km), from 2000-06 to today… |
| ★★ | [KNMI Data Platform radar precipitation datasets (Netherlands)](datasets/knmi-radar.md) | 2008 | KNMI publishes Dutch radar products as open data under CC BY 4.0: 5 min, 1 km, HDF5… |
| ★★ | [Lightning data options: MTG LI (free), Blitzortung, WWLLN, commercial…](datasets/lightning-sources.md) | 2026 | MTG LI (EUMETSAT, free, in use): |
| ★★ | [Cyprus airport METAR/SPECI reports (aviationweather.gov API)](datasets/metar-cyprus.md) | 2026 | `aviationweather.gov/api/data/metar?ids=LCPH,LCLK&hours=2&format=raw`: no key, free, a… |
| ★★ | [MeteoNet – open reference weather dataset by Météo-France](datasets/meteonet.md) | 2020 | Open data prepared by Météo-France for ML: 2016–2018, the NW and SE quarters of France;… |
| ★★ | [OPERA Data Information Model for HDF5 (ODIM_H5) v2.4](datasets/odim-h5.md) | 2021 | The European radar data exchange standard: `/what /where /how` metadata groups inside… |
| ★★ | [Open numerical weather prediction (NWP) data: Open-Meteo API, ECMWF…](datasets/open-meteo-nwp.md) | 2026 | Open-Meteo gives point forecasts for Girne (Kyrenia) from many models through a single… |
| ★★ | [EUMETNET OPERA radar composites & Open Radar Data (ORD) via MeteoGate](datasets/opera.md) | 2024 | OPERA composites are now open under CC BY 4.0: API + MQTT + anonymous S3 (24-hour rolling… |
| ★ | [ERA5 and ERA5-Land reanalysis (ECMWF / Copernicus C3S)](datasets/era5.md) | 2020 | ERA5: hourly, 0.25° (~28 km), 1940→, daily updates with ~5 day latency (ERA5T, final… |
| ★ | [Israel Meteorological Service (IMS) – radar images & station API](datasets/israel-ims.md) | 2024 | The IMS site publishes radar images as PNG/GIF overlays in 5–10 min steps; no official… |
| ★ | [Turkey MGM radar images (Antalya, Hatay, composite) – Cyprus coverage](datasets/mgm-turkey-radar.md) | 2026 | MGM lists 19 operational radars (mostly C-band, e.g. Antalya and Adana from the 2010–2012… |
| ★ | [RainBench: Towards Global Precipitation Forecasting from Satellite…](datasets/rainbench.md) | 2021 | de Witt et al. (AAAI 2021, FDL): a global precipitation forecasting benchmark that… |
| ★ | [SEVIR: Storm EVent ImagRy dataset (MIT Lincoln Lab)](datasets/sevir.md) | 2020 | ~10 000+ US storm events (2017–2019), each 4 hours, 384 km × 384 km, 5 min steps; NEXRAD… |

</details>

## Similar products and projects (15)

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★★ | [Buienradar — \"Buienradar 2 uur\" rain graph & public raintext API](projects/buienradar.md) | 2026 | The Netherlands' classic "rain in the next 2 hours" graph. Public raintext API: 24 lines,… |
| ★★★ | [Existing Cyprus / Northern Cyprus radar & weather apps and sites](projects/cyprus-kktc-radar-apps.md) | 2026 | Nobody offers a point-based, minute-level nowcast for Cyprus (no official or third-party… |
| ★★★ | [FMI — FMI-PPN probabilistic precipitation nowcasting (pysteps-based)](projects/fmi-nowcast.md) | 2022 | FMI's operational/research nowcast system: Lucas-Kanade optical flow + pysteps STEPS… |
| ★★★ | [Open-source nowcasting services & rain-alarm projects (GitHub survey)](projects/opensource-nowcasting-services.md) | 2026 | Core libraries: pySTEPS/pysteps (596★, last push 2026-12-08, active) and… |
| ★★★ | [MET Norway Nowcast API 2.0 (api.met.no) & Yr 90-minute nowcast](projects/yr-met-norway-nowcast.md) | 2026 | Open point API: `GET https://api.met.no/weatherapi/nowcast/2.0/complete?lat=..&lon=..`… |

<details>
<summary>Other 10 cards (★★ and ★)</summary>

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★ | [Apple Weather — Next-Hour Precipitation](projects/apple-weather-next-hour.md) | 2026 | Dark Sky's legacy: a location-specific, minute-by-minute rain chart for the next hour +… |
| ★★ | [Dark Sky — next-hour precipitation (\"down-to-the-minute\" rain…](projects/dark-sky-next-hour.md) | 2011 | An iOS app that started with a 2011 Kickstarter (~$40k); it cleaned data from NOAA's 140+… |
| ★★ | [DWD RADVOR (RV composite) & WarnWetter app](projects/dwd-radvor-warnwetter.md) | 2026 | DWD's operational radar nowcast (RADVOR) runs on the German composite, 1 km, 5 min steps,… |
| ★★ | [KNMI radar_forecast 2.0 — operational pySTEPS nowcast (NL)](projects/knmi-nowcast.md) | 2026 | KNMI Data Platform `radar_forecast` 2.0: deterministic 5-minute rainfall totals over the… |
| ★★ | [MeteoSwiss INCA-CH nowcasting system](projects/meteoswiss-inca.md) | 2026 | Operational analysis+nowcast system: 1 km grid, Switzerland + neighbouring area, 0–6 hour… |
| ★★ | [Rainbow.ai (Rainbow Weather) — AI nowcasting API](projects/rainbow-ai.md) | 2026 | Commercial AI nowcast: 1×1 km, 1-minute time resolution, horizon up to 4 hours, updated… |
| ★★ | [RainViewer — global radar mosaic & public Weather Maps API](projects/rainviewer.md) | 2026 | An app offering a worldwide radar mosaic + a free Weather Maps API… |
| ★ | [Met Office nowcasting (STEPS, PLUVIA, DGMR collaboration)](projects/met-office-nowcast.md) | 2026 | The Met Office nowcasting team focuses on the 0–2 hour scale (WMO definition 0–6 h). 2019… |
| ★ | [Meteomatics Weather API — 5-min precipitation & radar parameters](projects/meteomatics.md) | 2026 | Commercial API; the shortest rainfall accumulation interval is `precip_5min` (5, 10, 15,… |
| ★ | [Tomorrow.io — Weather API (minutely next-hour forecast)](projects/tomorrow-io.md) | 2026 | The forecast endpoint gives a minute-by-minute forecast for the next 60 minutes with its… |

</details>

## UI/UX (6)

| Relevance | Card | Year | Summary |
|---|---|---|---|
| ★★★ | [MapLibre GL JS + free basemaps: OpenFreeMap (positron/dark) and…](ux/basemap-maplibre.md) | 2026 | OpenFreeMap: free, no key, no request/view limits, commercial use allowed; styles… |
| ★★★ | [Turkish microcopy: precipitation states, intensity words, uncertainty…](ux/microcopy-tr.md) | 2026 | Dark Sky/Pirate Weather's 5 sentence structures (`for-hour`, `starting-in`,… |
| ★★★ | [Minimal UI/UX principles: NN/g heuristics, Laws of UX, Refactoring…](ux/minimal-ui-principles.md) | 2026 | Minimalism = signal-to-noise ratio, not an "empty look" (NN/g heuristic #8). The screen… |
| ★★★ | [Next-hour precipitation interface patterns: Dark Sky, Apple Weather,…](ux/next-hour-precip-patterns.md) | 2026 | The industry standard has two parts: (1) a one-sentence text summary ("Light rain… |
| ★★★ | [Accessible precipitation color palettes: NWS radar ramp, Sherman et…](ux/precip-color-palettes.md) | 2024 | The classic NWS reflectivity ramp (green→yellow→red→purple) has uneven gradients and… |
| ★★★ | [Communicating uncertainty in weather forecasts: Joslyn & Savelli,…](ux/uncertainty-communication.md) | 2021 | People already assume uncertainty in single-value forecasts (Morss et al. 2008) and… |

## Tag index

<details>
<summary>Cards by tag</summary>

- **api**: [metar-cyprus](datasets/metar-cyprus.md), [open-meteo-nwp](datasets/open-meteo-nwp.md), [rainviewer](projects/rainviewer.md)
- **attention**: [trebing-2021-smaat-unet](papers/trebing-2021-smaat-unet.md), [smaat-unet](libraries/smaat-unet.md)
- **attenuation**: [hitschfeld-1954-attenuation](papers/hitschfeld-1954-attenuation.md), [kraemer-2008-attenuation](papers/kraemer-2008-attenuation.md), [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [testud-2000-zphi](papers/testud-2000-zphi.md), [pyart](libraries/pyart.md), [wradlib](libraries/wradlib.md)
- **beam-blockage**: [bech-2003-beam-blockage](papers/bech-2003-beam-blockage.md), [diederich-2015-specific-attenuation](papers/diederich-2015-specific-attenuation.md), [fornasiero-2005-propagation-quality](papers/fornasiero-2005-propagation-quality.md), [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md), [wradlib](libraries/wradlib.md), [copernicus-dem](datasets/copernicus-dem.md), [cyprus-dom-radars](datasets/cyprus-dom-radars.md)
- **benchmark**: [ayzel-2019-rainymotion](papers/ayzel-2019-rainymotion.md), [shi-2017-trajgru](papers/shi-2017-trajgru.md), [pysteps-ml-benchmark-guide](libraries/pysteps-ml-benchmark-guide.md), [knmi-radar](datasets/knmi-radar.md), [meteonet](datasets/meteonet.md), [pysteps-data](datasets/pysteps-data.md), [rainbench](datasets/rainbench.md), [sevir](datasets/sevir.md), [tomorrow-io](projects/tomorrow-io.md)
- **c-band**: [gabella-2013-se-mediterranean-trmm](papers/gabella-2013-se-mediterranean-trmm.md), [kraemer-2008-attenuation](papers/kraemer-2008-attenuation.md), [morin-2007-mediterranean-qpe](papers/morin-2007-mediterranean-qpe.md)
- **calibration**: [diederich-2015-specific-attenuation](papers/diederich-2015-specific-attenuation.md), [kurki-2025-probability-calibration](papers/kurki-2025-probability-calibration.md), [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md), [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md), [cyprus-dom-radars](datasets/cyprus-dom-radars.md)
- **casa**: [ruzanski-2011-casa-darts](papers/ruzanski-2011-casa-darts.md), [ruzanski-2012-xband-predictability](papers/ruzanski-2012-xband-predictability.md)
- **cascade**: [foresti-2014-orography-predictability](papers/foresti-2014-orography-predictability.md), [pulkkinen-2020-anvil](papers/pulkkinen-2020-anvil.md), [seed-2003-sprog](papers/seed-2003-sprog.md), [seed-2013-steps](papers/seed-2013-steps.md)
- **cc-by**: [knmi-radar](datasets/knmi-radar.md), [opera](datasets/opera.md)
- **climatology**: [peleg-2012-emed-rain-cells](papers/peleg-2012-emed-rain-cells.md), [sioutas-2025-cyprus-cloud-seeding](papers/sioutas-2025-cyprus-cloud-seeding.md), [era5](datasets/era5.md), [gpm-imerg](datasets/gpm-imerg.md)
- **clutter**: [fornasiero-2005-propagation-quality](papers/fornasiero-2005-propagation-quality.md), [gabella-2002-clutter](papers/gabella-2002-clutter.md), [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [wradlib](libraries/wradlib.md)
- **coastal**: [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [peleg-2012-emed-rain-cells](papers/peleg-2012-emed-rain-cells.md)
- **commercial**: [meteomatics](projects/meteomatics.md), [rainbow-ai](projects/rainbow-ai.md), [tomorrow-io](projects/tomorrow-io.md)
- **complex-terrain**: [fornasiero-2005-propagation-quality](papers/fornasiero-2005-propagation-quality.md), [gabella-2002-clutter](papers/gabella-2002-clutter.md)
- **compositing**: [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [jurczyk-2020-qi-compositing](papers/jurczyk-2020-qi-compositing.md), [michelson-2018-baltrad](papers/michelson-2018-baltrad.md), [szturc-2011-quality-index](papers/szturc-2011-quality-index.md), [wradlib](libraries/wradlib.md)
- **consumer-app**: [apple-weather-next-hour](projects/apple-weather-next-hour.md), [buienradar](projects/buienradar.md), [dark-sky-next-hour](projects/dark-sky-next-hour.md), [rainviewer](projects/rainviewer.md)
- **convection**: [sioutas-2025-cyprus-cloud-seeding](papers/sioutas-2025-cyprus-cloud-seeding.md), [lightning-sources](datasets/lightning-sources.md)
- **convective**: [pulkkinen-2020-anvil](papers/pulkkinen-2020-anvil.md), [pulkkinen-2021-linda](papers/pulkkinen-2021-linda.md)
- **convgru**: [camilletti-2026-irene](papers/camilletti-2026-irene.md), [shi-2017-trajgru](papers/shi-2017-trajgru.md)
- **cross-check**: [israel-ims](datasets/israel-ims.md), [mgm-turkey-radar](datasets/mgm-turkey-radar.md)
- **crps**: [camilletti-2026-irene](papers/camilletti-2026-irene.md), [verification-metrics](papers/verification-metrics.md)
- **cyprus**: [gabella-2013-se-mediterranean-trmm](papers/gabella-2013-se-mediterranean-trmm.md), [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-neural-qpe-cyprus](papers/loulli-2025-neural-qpe-cyprus.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md), [sioutas-2025-cyprus-cloud-seeding](papers/sioutas-2025-cyprus-cloud-seeding.md), [copernicus-dem](datasets/copernicus-dem.md), [cyprus-dom-aws](datasets/cyprus-dom-aws.md), [cyprus-dom-radars](datasets/cyprus-dom-radars.md), [kaynak-taramasi-2026-12-16](datasets/kaynak-taramasi-2026-12-16.md), [metar-cyprus](datasets/metar-cyprus.md), [ogimet-synop](datasets/ogimet-synop.md), [open-meteo-nwp](datasets/open-meteo-nwp.md), [wis2-global-cache](datasets/wis2-global-cache.md), [cyprus-kktc-radar-apps](projects/cyprus-kktc-radar-apps.md)
- **deep-learning**: [agrawal-2019-unet](papers/agrawal-2019-unet.md), [andrychowicz-2023-metnet3](papers/andrychowicz-2023-metnet3.md), [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [camilletti-2026-irene](papers/camilletti-2026-irene.md), [espeholt-2022-metnet2](papers/espeholt-2022-metnet2.md), [franch-2020-stacked-generalization](papers/franch-2020-stacked-generalization.md), [gao-2022-earthformer](papers/gao-2022-earthformer.md), [gao-2023-prediff](papers/gao-2023-prediff.md), [gong-2024-cascast](papers/gong-2024-cascast.md), [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md), [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [ritvanen-2023-lcnn](papers/ritvanen-2023-lcnn.md), [shi-2015-convlstm](papers/shi-2015-convlstm.md), [shi-2017-trajgru](papers/shi-2017-trajgru.md), [sonderby-2020-metnet](papers/sonderby-2020-metnet.md), [trebing-2021-smaat-unet](papers/trebing-2021-smaat-unet.md), [yu-2024-diffcast](papers/yu-2024-diffcast.md), [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md), [sevir](datasets/sevir.md), [met-office-nowcast](projects/met-office-nowcast.md)
- **dem**: [bech-2003-beam-blockage](papers/bech-2003-beam-blockage.md), [copernicus-dem](datasets/copernicus-dem.md)
- **deterministic**: [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [gao-2022-earthformer](papers/gao-2022-earthformer.md), [seed-2003-sprog](papers/seed-2003-sprog.md), [dwd-radvor-warnwetter](projects/dwd-radvor-warnwetter.md)
- **dgmr**: [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [dgmr-tfhub](libraries/dgmr-tfhub.md), [skillful-nowcasting](libraries/skillful-nowcasting.md), [met-office-nowcast](projects/met-office-nowcast.md)
- **diffusion**: [gao-2023-prediff](papers/gao-2023-prediff.md), [gong-2024-cascast](papers/gong-2024-cascast.md), [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md), [yu-2024-diffcast](papers/yu-2024-diffcast.md), [ldcast](libraries/ldcast.md)
- **dual-pol**: [bringi-2001-polarimetric-radar](papers/bringi-2001-polarimetric-radar.md), [diederich-2015-specific-attenuation](papers/diederich-2015-specific-attenuation.md), [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [testud-2000-zphi](papers/testud-2000-zphi.md), [pyart](libraries/pyart.md), [cyprus-dom-radars](datasets/cyprus-dom-radars.md)
- **dwd**: [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [rainnet](libraries/rainnet.md)
- **eastern-mediterranean**: [peleg-2012-emed-rain-cells](papers/peleg-2012-emed-rain-cells.md), [israel-ims](datasets/israel-ims.md)
- **ensemble**: [bowler-2006-steps](papers/bowler-2006-steps.md), [camilletti-2026-irene](papers/camilletti-2026-irene.md), [franch-2020-stacked-generalization](papers/franch-2020-stacked-generalization.md), [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md), [panziera-2011-nora](papers/panziera-2011-nora.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [pulkkinen-2021-linda](papers/pulkkinen-2021-linda.md), [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [seed-2013-steps](papers/seed-2013-steps.md), [dgmr-tfhub](libraries/dgmr-tfhub.md), [fmi-nowcast](projects/fmi-nowcast.md), [knmi-nowcast](projects/knmi-nowcast.md)
- **event-catalogue**: [era5](datasets/era5.md), [gpm-imerg](datasets/gpm-imerg.md)
- **extreme-precipitation**: [gong-2024-cascast](papers/gong-2024-cascast.md), [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md)
- **file-format**: [gamic-hdf5](datasets/gamic-hdf5.md), [odim-h5](datasets/odim-h5.md)
- **foundation-model**: [aurora](libraries/aurora.md), [prithvi-wxc](libraries/prithvi-wxc.md)
- **free**: [crowd-weather-stations](datasets/crowd-weather-stations.md), [lightning-sources](datasets/lightning-sources.md), [metar-cyprus](datasets/metar-cyprus.md), [open-meteo-nwp](datasets/open-meteo-nwp.md)
- **gamic**: [xradar](libraries/xradar.md), [gamic-hdf5](datasets/gamic-hdf5.md)
- **gan**: [camilletti-2026-irene](papers/camilletti-2026-irene.md), [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [dgmr-tfhub](libraries/dgmr-tfhub.md)
- **generative**: [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md)
- **global**: [aurora](libraries/aurora.md), [prithvi-wxc](libraries/prithvi-wxc.md), [rainbench](datasets/rainbench.md), [rainbow-ai](projects/rainbow-ai.md)
- **google**: [agrawal-2019-unet](papers/agrawal-2019-unet.md), [andrychowicz-2023-metnet3](papers/andrychowicz-2023-metnet3.md), [espeholt-2022-metnet2](papers/espeholt-2022-metnet2.md), [sonderby-2020-metnet](papers/sonderby-2020-metnet.md)
- **gpm**: [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md)
- **ground-truth**: [crowd-weather-stations](datasets/crowd-weather-stations.md), [cyprus-dom-aws](datasets/cyprus-dom-aws.md), [kktc-meteor](datasets/kktc-meteor.md), [metar-cyprus](datasets/metar-cyprus.md), [ogimet-synop](datasets/ogimet-synop.md), [wunderground-girne-pws](datasets/wunderground-girne-pws.md)
- **growth-decay**: [germann-2006-limits-prediction](papers/germann-2006-limits-prediction.md), [pulkkinen-2020-anvil](papers/pulkkinen-2020-anvil.md), [pulkkinen-2021-linda](papers/pulkkinen-2021-linda.md)
- **hdf5**: [gamic-hdf5](datasets/gamic-hdf5.md), [odim-h5](datasets/odim-h5.md)
- **hko-7**: [beutler-2022-regional-transfer](papers/beutler-2022-regional-transfer.md), [shi-2017-trajgru](papers/shi-2017-trajgru.md)
- **huggingface**: [onescience-nowcasting](libraries/onescience-nowcasting.md), [skillful-nowcasting](libraries/skillful-nowcasting.md)
- **imerg**: [gpm-imerg](datasets/gpm-imerg.md), [rainbench](datasets/rainbench.md)
- **imgw**: [jurczyk-2020-qi-compositing](papers/jurczyk-2020-qi-compositing.md), [szturc-2011-quality-index](papers/szturc-2011-quality-index.md)
- **israel**: [gabella-2013-se-mediterranean-trmm](papers/gabella-2013-se-mediterranean-trmm.md), [morin-2007-mediterranean-qpe](papers/morin-2007-mediterranean-qpe.md), [israel-ims](datasets/israel-ims.md)
- **kdp**: [bringi-2001-polarimetric-radar](papers/bringi-2001-polarimetric-radar.md), [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [pyart](libraries/pyart.md)
- **kktc**: [kktc-meteor](datasets/kktc-meteor.md), [cyprus-kktc-radar-apps](projects/cyprus-kktc-radar-apps.md)
- **kyrenia**: [kktc-meteor](datasets/kktc-meteor.md), [ogimet-synop](datasets/ogimet-synop.md), [wunderground-girne-pws](datasets/wunderground-girne-pws.md)
- **lagrangian-persistence**: [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [germann-2004-probability-forecasts](papers/germann-2004-probability-forecasts.md), [germann-2006-limits-prediction](papers/germann-2006-limits-prediction.md), [mandapaka-2012-alpine-orography](papers/mandapaka-2012-alpine-orography.md), [ruzanski-2012-xband-predictability](papers/ruzanski-2012-xband-predictability.md)
- **latent-diffusion**: [gao-2023-prediff](papers/gao-2023-prediff.md), [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md)
- **lead-time**: [imhoff-2022-flood-early-warning](papers/imhoff-2022-flood-early-warning.md), [kurki-2025-probability-calibration](papers/kurki-2025-probability-calibration.md)
- **lifetime**: [foresti-2014-orography-predictability](papers/foresti-2014-orography-predictability.md), [ruzanski-2012-xband-predictability](papers/ruzanski-2012-xband-predictability.md)
- **lightning**: [sioutas-2025-cyprus-cloud-seeding](papers/sioutas-2025-cyprus-cloud-seeding.md), [eumetsat-msg-mtg](datasets/eumetsat-msg-mtg.md), [lightning-sources](datasets/lightning-sources.md)
- **linda**: [pulkkinen-2021-linda](papers/pulkkinen-2021-linda.md), [ritvanen-2023-lcnn](papers/ritvanen-2023-lcnn.md)
- **lucas-kanade**: [ayzel-2019-rainymotion](papers/ayzel-2019-rainymotion.md), [fmi-nowcast](projects/fmi-nowcast.md)
- **maple**: [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [germann-2004-probability-forecasts](papers/germann-2004-probability-forecasts.md), [mandapaka-2012-alpine-orography](papers/mandapaka-2012-alpine-orography.md), [turner-2004-maple](papers/turner-2004-maple.md)
- **mediterranean**: [camilletti-2026-irene](papers/camilletti-2026-irene.md), [morin-2007-mediterranean-qpe](papers/morin-2007-mediterranean-qpe.md)
- **medium-range**: [aurora](libraries/aurora.md), [rainbench](datasets/rainbench.md)
- **melting-layer**: [kitchen-1994-vpr-bright-band](papers/kitchen-1994-vpr-bright-band.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md)
- **metar**: [metar-cyprus](datasets/metar-cyprus.md), [ogimet-synop](datasets/ogimet-synop.md)
- **meteoswiss**: [leinonen-2023-ldcast](papers/leinonen-2023-ldcast.md), [ldcast](libraries/ldcast.md)
- **metnet**: [andrychowicz-2023-metnet3](papers/andrychowicz-2023-metnet3.md), [espeholt-2022-metnet2](papers/espeholt-2022-metnet2.md), [sonderby-2020-metnet](papers/sonderby-2020-metnet.md)
- **microcopy**: [microcopy-tr](ux/microcopy-tr.md), [next-hour-precip-patterns](ux/next-hour-precip-patterns.md)
- **minute-resolution**: [rainbow-ai](projects/rainbow-ai.md), [tomorrow-io](projects/tomorrow-io.md)
- **motion-estimation**: [bowler-2004-optical-flow](papers/bowler-2004-optical-flow.md), [laroche-1995-vet](papers/laroche-1995-vet.md), [ruzanski-2011-casa-darts](papers/ruzanski-2011-casa-darts.md)
- **mrms**: [agrawal-2019-unet](papers/agrawal-2019-unet.md), [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md)
- **neighbourhood**: [germann-2004-probability-forecasts](papers/germann-2004-probability-forecasts.md), [mandapaka-2012-alpine-orography](papers/mandapaka-2012-alpine-orography.md)
- **netherlands**: [knmi-radar](datasets/knmi-radar.md), [buienradar](projects/buienradar.md)
- **next-hour**: [apple-weather-next-hour](projects/apple-weather-next-hour.md), [buienradar](projects/buienradar.md), [dark-sky-next-hour](projects/dark-sky-next-hour.md), [next-hour-precip-patterns](ux/next-hour-precip-patterns.md)
- **nowcast**: [dwd-radvor-warnwetter](projects/dwd-radvor-warnwetter.md), [knmi-nowcast](projects/knmi-nowcast.md), [met-office-nowcast](projects/met-office-nowcast.md), [meteoswiss-inca](projects/meteoswiss-inca.md), [rainviewer](projects/rainviewer.md), [yr-met-norway-nowcast](projects/yr-met-norway-nowcast.md)
- **nowcasting**: [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [pysteps](libraries/pysteps.md)
- **nwp**: [meteonet](datasets/meteonet.md), [open-meteo-nwp](datasets/open-meteo-nwp.md)
- **nwp-blending**: [bowler-2006-steps](papers/bowler-2006-steps.md), [meteoswiss-inca](projects/meteoswiss-inca.md)
- **odim**: [michelson-2018-baltrad](papers/michelson-2018-baltrad.md), [xradar](libraries/xradar.md), [odim-h5](datasets/odim-h5.md)
- **odim-hdf5**: [opera](datasets/opera.md), [pysteps-data](datasets/pysteps-data.md), [wis2-global-cache](datasets/wis2-global-cache.md), [dwd-radvor-warnwetter](projects/dwd-radvor-warnwetter.md)
- **open-data**: [knmi-radar](datasets/knmi-radar.md), [meteonet](datasets/meteonet.md), [opera](datasets/opera.md), [dwd-radvor-warnwetter](projects/dwd-radvor-warnwetter.md), [knmi-nowcast](projects/knmi-nowcast.md), [meteoswiss-inca](projects/meteoswiss-inca.md), [yr-met-norway-nowcast](projects/yr-met-norway-nowcast.md)
- **open-source**: [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [opensource-nowcasting-services](projects/opensource-nowcasting-services.md)
- **operational**: [andrychowicz-2023-metnet3](papers/andrychowicz-2023-metnet3.md), [turner-2004-maple](papers/turner-2004-maple.md), [dwd-radvor-warnwetter](projects/dwd-radvor-warnwetter.md), [fmi-nowcast](projects/fmi-nowcast.md), [knmi-nowcast](projects/knmi-nowcast.md), [met-office-nowcast](projects/met-office-nowcast.md), [meteoswiss-inca](projects/meteoswiss-inca.md)
- **optical-flow**: [ayzel-2019-rainymotion](papers/ayzel-2019-rainymotion.md), [bowler-2004-optical-flow](papers/bowler-2004-optical-flow.md), [laroche-1995-vet](papers/laroche-1995-vet.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [pysteps](libraries/pysteps.md), [dark-sky-next-hour](projects/dark-sky-next-hour.md)
- **orography**: [foresti-2014-orography-predictability](papers/foresti-2014-orography-predictability.md), [franch-2020-stacked-generalization](papers/franch-2020-stacked-generalization.md), [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [mandapaka-2012-alpine-orography](papers/mandapaka-2012-alpine-orography.md), [panziera-2011-nora](papers/panziera-2011-nora.md)
- **physics-informed**: [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md), [nowcastnet-weights](libraries/nowcastnet-weights.md)
- **point-api**: [buienradar](projects/buienradar.md), [yr-met-norway-nowcast](projects/yr-met-norway-nowcast.md)
- **predictability**: [foresti-2014-orography-predictability](papers/foresti-2014-orography-predictability.md), [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [germann-2006-limits-prediction](papers/germann-2006-limits-prediction.md), [ruzanski-2012-xband-predictability](papers/ruzanski-2012-xband-predictability.md)
- **present-weather**: [metar-cyprus](datasets/metar-cyprus.md), [ogimet-synop](datasets/ogimet-synop.md)
- **pretrained**: [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [zhang-2023-nowcastnet](papers/zhang-2023-nowcastnet.md), [aurora](libraries/aurora.md), [dgmr-tfhub](libraries/dgmr-tfhub.md), [ldcast](libraries/ldcast.md), [nowcastnet-weights](libraries/nowcastnet-weights.md), [prithvi-wxc](libraries/prithvi-wxc.md), [rainnet](libraries/rainnet.md), [skillful-nowcasting](libraries/skillful-nowcasting.md)
- **push-notification**: [apple-weather-next-hour](projects/apple-weather-next-hour.md), [dark-sky-next-hour](projects/dark-sky-next-hour.md)
- **pws**: [crowd-weather-stations](datasets/crowd-weather-stations.md), [kaynak-taramasi-2026-12-16](datasets/kaynak-taramasi-2026-12-16.md), [wunderground-girne-pws](datasets/wunderground-girne-pws.md)
- **pysteps**: [imhoff-2020-nowcast-evaluation](papers/imhoff-2020-nowcast-evaluation.md), [imhoff-2022-flood-early-warning](papers/imhoff-2022-flood-early-warning.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [ritvanen-2023-lcnn](papers/ritvanen-2023-lcnn.md), [verification-metrics](papers/verification-metrics.md), [pysteps-ml-benchmark-guide](libraries/pysteps-ml-benchmark-guide.md), [pysteps-data](datasets/pysteps-data.md), [fmi-nowcast](projects/fmi-nowcast.md), [knmi-nowcast](projects/knmi-nowcast.md), [opensource-nowcasting-services](projects/opensource-nowcasting-services.md)
- **pytorch**: [earthformer](libraries/earthformer.md), [ldcast](libraries/ldcast.md), [nowcastnet-weights](libraries/nowcastnet-weights.md), [skillful-nowcasting](libraries/skillful-nowcasting.md), [smaat-unet](libraries/smaat-unet.md)
- **qc**: [bech-2003-beam-blockage](papers/bech-2003-beam-blockage.md), [gabella-2002-clutter](papers/gabella-2002-clutter.md)
- **qpe**: [hitschfeld-1954-attenuation](papers/hitschfeld-1954-attenuation.md), [jurczyk-2020-qi-compositing](papers/jurczyk-2020-qi-compositing.md), [kitchen-1994-vpr-bright-band](papers/kitchen-1994-vpr-bright-band.md), [loulli-2025-neural-qpe-cyprus](papers/loulli-2025-neural-qpe-cyprus.md), [marshall-1948-dsd](papers/marshall-1948-dsd.md), [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [morin-2007-mediterranean-qpe](papers/morin-2007-mediterranean-qpe.md), [szturc-2011-quality-index](papers/szturc-2011-quality-index.md), [pyart](libraries/pyart.md)
- **quality-index**: [fornasiero-2005-propagation-quality](papers/fornasiero-2005-propagation-quality.md), [jurczyk-2020-qi-compositing](papers/jurczyk-2020-qi-compositing.md), [michelson-2018-baltrad](papers/michelson-2018-baltrad.md), [szturc-2011-quality-index](papers/szturc-2011-quality-index.md), [odim-h5](datasets/odim-h5.md)
- **radar**: [cyprus-dom-radars](datasets/cyprus-dom-radars.md), [meteonet](datasets/meteonet.md), [mgm-turkey-radar](datasets/mgm-turkey-radar.md), [wis2-global-cache](datasets/wis2-global-cache.md), [meteomatics](projects/meteomatics.md), [precip-color-palettes](ux/precip-color-palettes.md)
- **radar-composite**: [knmi-radar](datasets/knmi-radar.md), [opera](datasets/opera.md), [pysteps-data](datasets/pysteps-data.md)
- **radar-qc**: [pyart](libraries/pyart.md), [wradlib](libraries/wradlib.md)
- **rain-gauge**: [ebert-2004-sydney-fdp-verification](papers/ebert-2004-sydney-fdp-verification.md), [loulli-2025-neural-qpe-cyprus](papers/loulli-2025-neural-qpe-cyprus.md), [crowd-weather-stations](datasets/crowd-weather-stations.md), [cyprus-dom-aws](datasets/cyprus-dom-aws.md), [kktc-meteor](datasets/kktc-meteor.md), [meteonet](datasets/meteonet.md), [wunderground-girne-pws](datasets/wunderground-girne-pws.md)
- **rainnet**: [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [rainnet](libraries/rainnet.md)
- **rainymotion**: [ayzel-2019-rainymotion](papers/ayzel-2019-rainymotion.md), [imhoff-2020-nowcast-evaluation](papers/imhoff-2020-nowcast-evaluation.md), [opensource-nowcasting-services](projects/opensource-nowcasting-services.md)
- **real-time**: [cyprus-dom-aws](datasets/cyprus-dom-aws.md), [wis2-global-cache](datasets/wis2-global-cache.md)
- **refractivity**: [bech-2003-beam-blockage](papers/bech-2003-beam-blockage.md), [fornasiero-2005-propagation-quality](papers/fornasiero-2005-propagation-quality.md)
- **reimplementation**: [onescience-nowcasting](libraries/onescience-nowcasting.md), [skillful-nowcasting](libraries/skillful-nowcasting.md)
- **s-prog**: [ebert-2004-sydney-fdp-verification](papers/ebert-2004-sydney-fdp-verification.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [seed-2003-sprog](papers/seed-2003-sprog.md)
- **satellite**: [sonderby-2020-metnet](papers/sonderby-2020-metnet.md), [eumetsat-msg-mtg](datasets/eumetsat-msg-mtg.md), [kaynak-taramasi-2026-12-16](datasets/kaynak-taramasi-2026-12-16.md), [rainbench](datasets/rainbench.md)
- **scale-dependence**: [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [germann-2004-probability-forecasts](papers/germann-2004-probability-forecasts.md), [seed-2003-sprog](papers/seed-2003-sprog.md)
- **semi-lagrangian**: [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [turner-2004-maple](papers/turner-2004-maple.md)
- **sevir**: [gao-2022-earthformer](papers/gao-2022-earthformer.md), [gao-2023-prediff](papers/gao-2023-prediff.md), [gong-2024-cascast](papers/gong-2024-cascast.md), [yu-2024-diffcast](papers/yu-2024-diffcast.md), [earthformer](libraries/earthformer.md)
- **small-model**: [trebing-2021-smaat-unet](papers/trebing-2021-smaat-unet.md), [smaat-unet](libraries/smaat-unet.md)
- **steps**: [bowler-2004-optical-flow](papers/bowler-2004-optical-flow.md), [bowler-2006-steps](papers/bowler-2006-steps.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [seed-2013-steps](papers/seed-2013-steps.md), [fmi-nowcast](projects/fmi-nowcast.md), [met-office-nowcast](projects/met-office-nowcast.md)
- **synop**: [kktc-meteor](datasets/kktc-meteor.md), [ogimet-synop](datasets/ogimet-synop.md), [wis2-global-cache](datasets/wis2-global-cache.md)
- **tiles**: [opensource-nowcasting-services](projects/opensource-nowcasting-services.md), [rainviewer](projects/rainviewer.md)
- **trajgru**: [beutler-2022-regional-transfer](papers/beutler-2022-regional-transfer.md), [franch-2020-stacked-generalization](papers/franch-2020-stacked-generalization.md), [shi-2017-trajgru](papers/shi-2017-trajgru.md)
- **transformer**: [gao-2022-earthformer](papers/gao-2022-earthformer.md), [earthformer](libraries/earthformer.md)
- **uk**: [ravuri-2021-dgmr](papers/ravuri-2021-dgmr.md), [dgmr-tfhub](libraries/dgmr-tfhub.md)
- **uncertainty**: [szturc-2011-quality-index](papers/szturc-2011-quality-index.md), [uncertainty-communication](ux/uncertainty-communication.md)
- **unet**: [agrawal-2019-unet](papers/agrawal-2019-unet.md), [ayzel-2020-rainnet](papers/ayzel-2020-rainnet.md), [trebing-2021-smaat-unet](papers/trebing-2021-smaat-unet.md), [rainnet](libraries/rainnet.md), [smaat-unet](libraries/smaat-unet.md)
- **verification**: [ebert-2004-sydney-fdp-verification](papers/ebert-2004-sydney-fdp-verification.md), [imhoff-2020-nowcast-evaluation](papers/imhoff-2020-nowcast-evaluation.md), [imhoff-2022-flood-early-warning](papers/imhoff-2022-flood-early-warning.md), [mandapaka-2012-alpine-orography](papers/mandapaka-2012-alpine-orography.md), [pulkkinen-2019-pysteps](papers/pulkkinen-2019-pysteps.md), [verification-metrics](papers/verification-metrics.md), [pysteps-ml-benchmark-guide](libraries/pysteps-ml-benchmark-guide.md), [pysteps](libraries/pysteps.md)
- **vet**: [germann-2002-scale-predictability](papers/germann-2002-scale-predictability.md), [laroche-1995-vet](papers/laroche-1995-vet.md), [turner-2004-maple](papers/turner-2004-maple.md)
- **vil**: [pulkkinen-2020-anvil](papers/pulkkinen-2020-anvil.md), [sevir](datasets/sevir.md)
- **vpr**: [germann-2022-radar-complex-orography](papers/germann-2022-radar-complex-orography.md), [kitchen-1994-vpr-bright-band](papers/kitchen-1994-vpr-bright-band.md)
- **weather-api**: [meteomatics](projects/meteomatics.md), [tomorrow-io](projects/tomorrow-io.md)
- **wradlib**: [bech-2003-beam-blockage](papers/bech-2003-beam-blockage.md), [gabella-2002-clutter](papers/gabella-2002-clutter.md), [hitschfeld-1954-attenuation](papers/hitschfeld-1954-attenuation.md), [kraemer-2008-attenuation](papers/kraemer-2008-attenuation.md), [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [testud-2000-zphi](papers/testud-2000-zphi.md)
- **x-band**: [diederich-2015-specific-attenuation](papers/diederich-2015-specific-attenuation.md), [hitschfeld-1954-attenuation](papers/hitschfeld-1954-attenuation.md), [loulli-2024-cyprus-radar-calibration](papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-neural-qpe-cyprus](papers/loulli-2025-neural-qpe-cyprus.md), [loulli-2025-xband-gpm-calibration](papers/loulli-2025-xband-gpm-calibration.md), [matrosov-2005-xband-qpe](papers/matrosov-2005-xband-qpe.md), [ruzanski-2011-casa-darts](papers/ruzanski-2011-casa-darts.md), [ruzanski-2012-xband-predictability](papers/ruzanski-2012-xband-predictability.md), [sioutas-2025-cyprus-cloud-seeding](papers/sioutas-2025-cyprus-cloud-seeding.md), [testud-2000-zphi](papers/testud-2000-zphi.md), [cyprus-dom-radars](datasets/cyprus-dom-radars.md)
- **xarray**: [pysteps](libraries/pysteps.md), [wradlib](libraries/wradlib.md), [xradar](libraries/xradar.md)
- **z-r**: [loulli-2025-neural-qpe-cyprus](papers/loulli-2025-neural-qpe-cyprus.md), [marshall-1948-dsd](papers/marshall-1948-dsd.md), [morin-2007-mediterranean-qpe](papers/morin-2007-mediterranean-qpe.md)

</details>
