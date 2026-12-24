# Glossary

Terms that come up often in the docs, in alphabetical order.

| Term | Meaning |
|---|---|
| **ADR** | *Architecture Decision Record.* A short document that records a decision, its reasons and its trade-offs. Under `docs/decisions/`. |
| **AWS** | *Automatic Weather Station.* The Department of Meteorology's automatic stations; they give 10-minute rainfall. All of them are in the south of the island. |
| **Beam blockage** | When a mountain blocks the path of the radar beam. Over Girne (Kyrenia), the Beşparmak (Kyrenia) range blocks the lowest beams. |
| **Brier score** | The error of a probability forecast (0 = perfect). Lower is better. |
| **BSS** | *Brier Skill Score.* How much the Brier score improves over the climatological average. 0 = no better than climatology, 1 = perfect. |
| **Clutter** | Echo that is not rain: mountains, sea waves, buildings. It needs to be filtered out. |
| **Composite** | The two radars' images merged into one map. |
| **CSI** | *Critical Success Index.* Hits / (hits + misses + false alarms). 1 is perfect, 0 means it never hits. |
| **dBZ** | The unit of radar reflectivity. Roughly: 20 dBZ drizzle, 40 dBZ a shower, 50+ dBZ very heavy. |
| **DEM** | Digital elevation model. Used to compute where mountains block the radar beam. |
| **Elevation** | The upward angle of the radar antenna. The lowest angle sees the rain closest to the ground. |
| **Ensemble** | Many slightly different copies (members) of the same forecast. The share of members that show rain gives the probability. |
| **FAR** | *False Alarm Ratio.* The share of "rain is coming" cases where it didn't rain. Lower is better. |
| **GAMIC HDF5** | The file format of the Cyprus radars. It is not the standard ODIM; we have our own reader. |
| **LCA / PFO** | The codes of the Larnaca (Rizoelia) and Paphos (Nata) radars. |
| **Lead time** | How many minutes ahead the forecast is made for (0–60 min). |
| **LK** | Lucas–Kanade. A method that derives the motion of rain from consecutive radar images. |
| **MFB** | *Mean Field Bias.* The radar's average offset from ground gauges; a single-number calibration correction. |
| **MTG** | Europe's new-generation weather satellite (Meteosat Third Generation). Cloud mask and lightning data. |
| **Netatmo** | Personal weather stations; some have a rain gauge. The only source of ground observations in the north. |
| **Nowcast** | A very short-range (0–2 hour) forecast. It is made by moving the latest observations forward instead of using a weather model. |
| **POD** | *Probability of Detection.* The share of actual rain cases that were known in advance. Higher is better. |
| **pysteps** | An open-source nowcasting library. It provides STEPS and the motion methods. |
| **RainNet** | A ready-made deep learning nowcast model trained on German radar data. We only run it. |
| **STEPS** | A probabilistic nowcast method that moves rain along its direction of motion and adds scale-dependent growth and decay. |
| **SYNOP** | The standard hourly report from weather stations. The ground source for the question "was there rain in the last hour?". |
| **VPR** | Vertical profile of reflectivity. Tries to correct for rain looking different as the beam gets higher. |
| **X-band** | A radar frequency band (~3 cm wavelength). Small and cheap, but the signal weakens in heavy rain. |
| **Z-R** | The formula that converts reflectivity (Z) to rain rate (R, mm/hour). Here Z = 200·R^1.6. |
