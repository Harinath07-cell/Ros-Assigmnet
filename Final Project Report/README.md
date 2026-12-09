# Final Project Report – ROS 2 Mobile Robotics (Assignments 1–5)

| Path | What it is |
|---|---|
| `Report/Final_Project_Report.md / .html / .pdf` | Consolidated report: overview, objectives, architecture, software/hardware, implementation of each assignment, workflow, commands, problems and solutions, test results, recording references, deliverables checklist, conclusions |
| `Report/figures/system_architecture.png` | System architecture diagram |
| `Report/figures/A4_map_vs_world_overlay.png`, `A5_navigation_paths.png` | Result plots copied from Assignments 4 and 5 |
| `Screenshots/` | Unmodified copies of key screenshots from each assignment, prefixed `A1_` … `A5_` (originals are in each assignment's `Screenshots/` folder) |
| `Phase1_Environment_Inspection.md` | Phase 1 log: the state of the VM before any installation |

The complete evidence list, with a check of every required deliverable, is in `../Master Evidence Index/Master_Evidence_Index.md`.

## Folder overview

```
Robotics_Assignments/
├── Assignment 1/   TurtleBot3 name drawing (HARINATH)
├── Assignment 2/   Harinath 2WD robot from Fusion 360: CAD, STL, URDF/Xacro, RViz, Gazebo
├── Assignment 3/   Custom Gazebo world, LiDAR + camera, keyboard teleop
├── Assignment 4/   SLAM Toolbox mapping; Maps/map.pgm + map.yaml
├── Assignment 5/   AMCL + Nav2 autonomous navigation
├── Final Project Report/
└── Master Evidence Index/
```

Each assignment folder contains `README.md`, `Evidence_Index.md`, `Report/` (md, html, pdf), `Screenshots/`, `Screen Recordings/`, `Logs/` and `Source Code/`, plus `Configuration Files/` or other assignment-specific folders.

## Evidence tools

`Evidence Tools/` contains the helper scripts used to produce the evidence:
- `shot.sh`: screenshot with blank-frame check and evidence log entry;
- `rec_start.sh` / `rec_stop.sh`: screen recording, fully decoded to verify it;
- `term.sh`: visible ROS terminal;
- `md2pdf.py`: report to PDF;
- `master_index.py`: master evidence index;
- `sync_outputs.sh`: mirror copy;
- `01_install_ros2_humble.sh`: setup;
- the demo input helpers (`teleop_turn_to.py`, `teleop_drive_to.py`, `rviz_goal.sh`, `place.sh`).
