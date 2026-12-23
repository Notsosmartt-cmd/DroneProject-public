# Credits and licences

The code and documents in this repo are under the GNU AGPL v3.0 (see [LICENSE](LICENSE)), except for the parts listed here.

## In the repo

| Part | Source | Licence |
|---|---|---|
| Walking and standing motion in `sim/gazebo/models/actor_*` | [Bandai Namco Research motion dataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset), (c) 2022 Bandai Namco Research Inc. Clips retargeted to another body and looped | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| Bodies of the same figures | Made with [MPFB](https://static.makehumancommunity.org/mpfb.html), the MakeHuman plugin for Blender | CC0 |
| Trousers: `elvs_male_trouser` | Elvaerwyn, MakeHuman community | CC BY |
| Trousers: `mindfront_male_trousers_1` | Mindfront, MakeHuman community | CC BY 4.0 |
| Trousers: `punkduck_male_classic_jeans` | punkduck, MakeHuman community | CC BY 4.0 |
| Trousers: `cortu_cargo_pants` | Cortu Johnstone, MakeHuman community | CC0 |
| `sim/gazebo/px4_patches/` and the vehicle model in `sim/gazebo/models/qav250/` | Changes to, and a model adapted from, [PX4](https://github.com/PX4/PX4-Autopilot) | BSD 3-Clause |
| `tools/flight_evidence/` | Adapted from [OpenClawStreamClipper](https://github.com/Notsosmartt-cmd/OpenClawStreamClipper) | MIT |

**The five `actor_*` figure models as a whole are CC BY-NC 4.0:** not for commercial use. They are not covered by the AGPL.

The print on the shirt belongs to the shirt's maker. It appears on the simulated figure only so that the shirt can be recognised.

## Used, but not in the repo

- The worlds load the Gazebo Fuel model "actor" by Mingfei, CC BY 4.0.
- Pictures in `docs/sim-reference/` show renders of scenes from BlendKit and BlendSwap, with skies and ground textures from [Poly Haven](https://polyhaven.com) (CC0).
- [Ultralytics YOLO11](https://github.com/ultralytics/ultralytics) (AGPL-3.0), NCNN, OpenCV, MAVSDK, Gazebo and libcamera.
