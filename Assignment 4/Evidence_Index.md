# Assignment 4 – Evidence Index

Generated from `Logs/evidence_log.csv`, which the capture scripts wrote as each file was saved. Times are IST, 4 November 2026, captured inside the Ubuntu VM (display :0, 1280×800).

| # | Evidence file | Captured | Stage | Description | What it proves |
|---|---|---|---|---|---|
| 1 | `Screenshots/01_slam_params_frames_topics.png` | 2026-11-04 10:03:17 | Configuration | slam_params.yaml lines 1-35: frames (map/odom/base_footprint), /scan topic, sim time, resolution and laser range | SLAM Toolbox is configured for this robot's frames and LiDAR |
| 2 | `Screenshots/02_slam_params_matching_loop_closure.png` | 2026-11-04 10:03:22 | Configuration | slam_params.yaml lines 36-end: scan matching, loop closure and odometry-trust settings, changed values marked | Tuned scan-matching and loop-closure parameters |
| 3 | `Screenshots/03_slam_launch_py.png` | 2026-11-04 10:03:34 | Configuration | slam_launch.py: includes the Assignment 3 world/robot launch, starts async_slam_toolbox_node with slam_params.yaml and RViz with the SLAM layout | SLAM launch file reuses the existing simulation |
| 4 | `Screenshots/04_build_harinath_bot_slam.png` | 2026-11-04 10:03:59 | Build | colcon build of harinath_bot_slam, its executables and package layout (config, launch, rviz, maps) | The SLAM package builds and installs |
| 5 | `Screenshots/05_slam_started_initial_map.png` | 2026-11-04 10:04:34 | SLAM start | slam_launch.py running: Gazebo custom world (left), RViz with the first SLAM map from a single scan at the start pose (right) | SLAM Toolbox builds a map from the LiDAR as soon as it starts |
| 6 | `Screenshots/06_nodes_and_topics.png` | 2026-11-04 10:06:06 | Verification | ros2 node list and topic info: slam_toolbox running, /scan has 1 publisher (LiDAR plugin) subscribed by slam_toolbox and RViz, /map and /map_metadata published by slam_toolbox | SLAM node is connected to the LiDAR and publishes the map |
| 7 | `Screenshots/07_tf_tree_map_odom_base.png` | 2026-11-04 10:07:06 | Verification | TF tree from ros2 run tf2_tools view_frames: map -> odom (slam_toolbox) -> base_footprint (diff drive) -> base_link -> wheels, caster, camera and lidar_scan_link | Complete TF chain required by SLAM |
| 8 | `Screenshots/08_mapping_progress_east_north.png` | 2026-11-04 10:08:58 | Mapping | Mapping progress after teleop segment 1 (east side and north corridor): walls, inner wall B, green cylinder mapped; west and south still partly unknown (grey) | Map grows as the robot explores |
| 9 | `Screenshots/09_mapping_progress_west_room.png` | 2026-11-04 10:10:49 | Mapping | Mapping progress after segment 2: west room behind inner wall A and the yellow cylinder mapped; south side still partly unknown | Exploration extends the map into the separate west room |
| 10 | `Screenshots/10_mapping_complete_rviz.png` | 2026-11-04 10:13:37 | Mapping complete | Complete SLAM map in RViz after exploring the whole world and returning to the start: outer walls, inner walls A and B and all five obstacles; yellow = odometry path | Full occupancy-grid map of the custom world built live by SLAM Toolbox |
| 11 | `Screenshots/11_map_saver_cli_saved.png` | 2026-11-04 10:14:25 | Map saving | nav2_map_server map_saver_cli saving the live /map to maps/map.pgm + maps/map.yaml (162 x 122 cells at 0.05 m); drift log: max map->odom correction 0.022 m / 0.81 deg over 242 samples | Real map files saved from the SLAM map topic |
| 12 | `Screenshots/12_saved_map_pgm_and_map_report.png` | 2026-11-04 10:15:04 | Map saving | Saved map.pgm (shown 4x enlarged) next to map_report: 162 x 122 cells, 44.03 m^2 free, map and odom poses agree to 6 mm | The saved map file contains the whole world |
| 13 | `Screenshots/13_map_accuracy_vs_world.png` | 2026-11-04 10:15:53 | Map verification | check_map_accuracy: saved map compared with custom_world.sdf geometry - every occupied cell within 7.7 cm of a true wall/obstacle outline (mean 2.7 cm); walls 100 % covered | The SLAM map is geometrically accurate against ground truth |
| 14 | `Screen Recordings/Assignment_4_SLAM_Mapping.mp4` | 2026-11-04 10:16:39 | Demonstration | Full Assignment 4 demo: SLAM config files, build, slam_launch.py, node/topic/TF checks, keyboard-teleop exploration with live map growth in RViz, map_saver_cli, saved map and accuracy check (duration 801 s) | SLAM mapping performed live and the real map saved |

The screen recording ran from about 10:03 to 10:16:39. Screenshots 01–13 were all taken during it.

## Supporting files (not screenshots)

| File | Content |
|---|---|
| `Maps/map.pgm`, `Maps/map.yaml` | Map saved by `map_saver_cli` at 10:13–10:14 from the live `/map` topic |
| `Maps/map_preview_4x.png` | `map.pgm` enlarged 4× (nearest neighbour), no other change |
| `Logs/slam_map_odom_correction_log.csv` | `map_odom_logger` output during the recorded run (242 samples) |
| `Logs/drive_logs/drive_seg1-3.txt` | Output of the teleop key helper for the three exploration segments |
| `Logs/map_accuracy_check.txt` | `check_map_accuracy` output for the saved map |
| `Logs/tf_frames.pdf` | `view_frames` output (rendered in screenshot 07) |
| `Logs/slam_failure_investigation.md` | Dry run 1 SLAM failure, ground-truth comparison and parameter fix |
| `Logs/dry_runs/` | Headless test map and launch log, dry-run drive outputs, first-attempt parameter file, dry run 2 correction log |
| `Logs/ros_launch_logs/` | ROS launch logs of the recorded run and both dry runs; slam_toolbox node log |
| `Logs/recording_frames_contact_sheet.png` | Six frames extracted with ffmpeg from the recording (0:20, 2:00, 3:20, 5:30, 8:40, 12:40) |
| `Report/figures/map_vs_world_overlay.png` | Plot: saved map with the true outlines from `custom_world.sdf` |
| `Report/figures/slam_correction_over_time.png` | Plot of `slam_map_odom_correction_log.csv` |

## Notes

- No screenshot was deleted or retaken in this assignment.
- The ros2 CLI crash dialog (broken pipe) and the daemon restart at about 2:00–3:00 in the recording are real and are explained in Report Section 11.
- Dry runs 1 and 2 were not recorded on video. Their text outputs are in `Logs/dry_runs/`.
