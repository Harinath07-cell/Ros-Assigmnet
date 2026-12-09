# Assignment 2 – 2WD Robot Modelling and Visualization

**Student:** Harinath  **Platform:** ROS 2 Humble · Gazebo 11 · RViz2 · Fusion 360 CAD model
**Date of implementation and test:** 3 November 2026

---

## 1. Assignment Title

2WD Robot Modelling and Visualization – turning the existing Fusion 360 robot model into a ROS 2
robot description and displaying it in RViz and Gazebo.

## 2. Objective

Use the student's own Fusion 360 design (`Harinath-ros.f3d`) and its STL exports to build a
URDF/Xacro description of the two-wheel-drive robot with correct geometry, inertial, visual and
collision properties and a differential drive, then visualise it in RViz and simulate it in Gazebo.

## 3. Requirements

| Requirement | How it was met |
|---|---|
| Inspect the CAD directory, identify f3d and STL files | Section 6.1, screenshots 01–03 |
| Map STL files to chassis, wheels, caster, motors, sensors | Mesh analysis by size/position/volume (Section 6.2) |
| Preserve originals, create working copies | Originals untouched; byte-identical copies in `CAD Model/`, `STL Meshes/` and the package (MD5 verified) |
| Reference meshes in URDF/Xacro, verify paths | `package://harinath_bot_description/meshes/*.stl`, resolved in RViz and Gazebo (screenshots 05, 09, 12) |
| Chassis, two drive wheels, caster, LiDAR and camera mounts | Links `base_link`, `left_wheel`, `right_wheel`, `caster_link`, `lidar_link`, `camera_link` |
| DC motors, if represented | **Not represented** in the CAD export (no motor body or STL) – not invented; motor mass included in the chassis mass |
| Base link, wheel joints, fixed joints, sensor links | 2 continuous + 4 fixed joints (Section 9) |
| Inertial, visual, collision properties | Section 10 |
| Differential drive | `libgazebo_ros_diff_drive.so`, tested (screenshot 13) |
| Launch files, colcon build | `display.launch.py`, `gazebo.launch.py`; build in screenshot 08 |
| RViz and Gazebo visualisation | Screenshots 09–14, recording |
| Verify geometry, troubleshoot mesh/TF errors | Automated geometry check: 0.000 mm error; TF tree complete (screenshot 14) |

## 4. Software and Hardware Used

| Item | Version / detail |
|---|---|
| Host / guest | Windows + Oracle VirtualBox; Ubuntu 22.04.5 LTS, 4 vCPU, 19 GiB RAM |
| ROS 2 | Humble (`robot_state_publisher`, `joint_state_publisher(_gui)`, `xacro`, `rviz2`, `tf2_tools`) |
| Simulator | Gazebo Classic 11.10.2 with `gazebo_ros_pkgs` (`gazebo_plugins`) |
| CAD | Autodesk Fusion 360 design `Harinath-ros.f3d` and 6 binary STL exports (on the Windows host) |
| Tools written | `stl_info.py` (mesh analysis), `render_stl_assembly.py`, `check_geometry.py` (Python 3.10, numpy, matplotlib) |

## 5. Environment Configuration

* The Windows folder `C:\Users\Dell\Downloads` is shared with the VM through a VirtualBox shared
  folder mounted at `/mnt/win_downloads`, so the CAD folder
  `C:\Users\Dell\Downloads\ROS FInal Assignment\fushion-model` is read directly from Ubuntu.
* Workspace `~/ros2_ws`, package `harinath_bot_description` (ament_cmake).
* Gazebo environment set in the launch file: `GAZEBO_MODEL_DATABASE_URI=''`, Gazebo's own model and
  resource paths, and the parent of the package share directory on `GAZEBO_MODEL_PATH` so
  `package://` mesh URIs resolve (the same fixes that were needed in Assignment 1).

## 6. Implementation Methodology

### 6.1 CAD inspection

![CAD directory](../Screenshots/01_cad_directory_contents.png)

*Screenshot 01 – the original `fushion-model` folder (one Fusion 360 design and six STL files), the working copies in `Assignment 2/CAD Model` and `STL Meshes`, and the STL checksums.*

Fusion 360 does not run on Linux, so the design itself could not be opened inside the VM. The
`.f3d` file is a ZIP archive with zstd-compressed entries; it contains the preview image Fusion
renders when the design is saved. That image was extracted (`Previews/big.png`) and is shown below.
It is Fusion's own rendering of the design, not a screenshot of the Fusion window.

![f3d preview](../Screenshots/02_cad_model_f3d_preview.png)

*Screenshot 02 – preview stored inside `Harinath-ros.f3d`: box chassis with the engraved name "Harinath", two large drive wheels, a cylindrical LiDAR housing and a cube camera on top.*

### 6.2 STL analysis and part identification

All STL files are binary exports (`STLB ATF 15.17` header, Fusion 360). A small tool (`stl_info.py`)
reads the triangles and reports the bounding box, size, centroid and enclosed volume.

![STL analysis](../Screenshots/03_stl_mesh_analysis.png)

*Screenshot 03 – analysis of all six STL files.*

| STL file | Triangles | Size (mm) | Position (mm) | Identified as |
|---|---|---|---|---|
| `base_link (1).stl` | 6 700 | 302 × 330 × 170 | z 50…220, centred | **Chassis** (+2 mm on +X = embossed "Harinath") |
| `left_wheel.stl` | 740 | Ø200 × 50 | centre (−100, −190, 100) | Drive wheel on CAD −Y |
| `right_wheel.stl` | 740 | Ø200 × 50 | centre (−100, +190, 100) | Drive wheel on CAD +Y |
| `castor_wheel.stl` | 16 466 | 80 × 80 × 50 | x 43…123, z 0…50 | **Caster ball** (Ø80, top cut at chassis bottom) |
| `Harinath-ros.stl` | 736 | Ø100 × 30 | z 220…250, centred | **LiDAR housing** (volume 235 574 mm³ = π·50²·30) |
| `camera.stl` | 12 | 30 × 30 × 25 | centre (100.5, 0, 212.5) | **Camera** |

Findings:

* **Units are millimetres, Z is up, the ground is z = 0.** All six parts were exported in the
  same assembly frame, so they already sit in their correct relative positions (screenshot 04).
* **Front = CAD +X**: the camera, the caster and the engraved name are on +X; the drive wheels are
  at the rear (x = −100 mm).
* **Left/right naming**: with +X forward and +Y left (ROS REP-103), Fusion's `left_wheel.stl`
  (at −Y) is the robot's *right* wheel. The URDF links follow ROS conventions and use the meshes
  crosswise; this is documented in the Xacro header.
* **Motors**: no motor body exists in the export, so motors are not modelled as separate links.
* The model is directly suitable for ROS: no re-export or conversion was needed, only scaling
  (0.001) and a per-link offset.

![STL assembly render](../Screenshots/04_stl_files_assembled_render.png)

*Screenshot 04 – the six STL files rendered together with matplotlib (isometric and top view): they form the complete robot without any manual placement.*

### 6.3 Frame design

`base_footprint` is on the ground below the midpoint of the drive-wheel axle; `base_link` is 0.1 m
above it at the axle midpoint (CAD point (−100, 0, 100) mm), which is the rotation centre of the
differential drive. Every mesh is scaled by 0.001 and its visual origin is set to *minus* the CAD
position of its link origin, so it appears exactly where the CAD placed it.

| Link | Parent | Joint | Joint origin (m) | CAD position of link origin (mm) |
|---|---|---|---|---|
| base_link | base_footprint | fixed | (0, 0, 0.100) | (−100, 0, 100) |
| left_wheel | base_link | **continuous**, axis Y | (0, +0.190, 0) | (−100, +190, 100) |
| right_wheel | base_link | **continuous**, axis Y | (0, −0.190, 0) | (−100, −190, 100) |
| caster_link | base_link | fixed | (0.1827, 0, −0.060) | (82.7, 0, 40) |
| lidar_link | base_link | fixed | (0.100, 0, 0.135) | (0, 0, 235) |
| camera_link | base_link | fixed | (0.2005, 0, 0.1125) | (100.5, 0, 212.5) |

## 7. Step-by-Step Procedure

1. Read the CAD folder through the shared folder; copied the `.f3d` and STL files into
   `Assignment 2/CAD Model` and `STL Meshes` (copies verified with `cmp`/MD5; originals untouched).
2. Analysed the STLs (units, frame, part identity) and rendered them together.
3. Created `harinath_bot_description` with `meshes/` (renamed copies without spaces:
   `base_link.stl`, `lidar.stl`, `caster_wheel.stl`, …), `urdf/`, `launch/`, `rviz/`, `worlds/`.
4. Wrote `harinath_bot.urdf.xacro` and `harinath_bot.gazebo.xacro`.
5. Built with colcon, validated with `check_urdf`, verified geometry with `check_geometry.py`.
6. Launched `display.launch.py` (RViz + joint sliders), checked the model, wheel joints and TF.
7. Launched `gazebo.launch.py`, spawned the robot, drove it with `/cmd_vel`, checked odometry.
8. Generated the TF tree with `view_frames`.

## 8. Important Commands Executed

```bash
python3 tools/stl_info.py "/mnt/win_downloads/ROS FInal Assignment/fushion-model/"*.stl
cd ~/ros2_ws && colcon build --symlink-install --packages-select harinath_bot_description
source install/setup.bash
xacro src/harinath_bot_description/urdf/harinath_bot.urdf.xacro > /tmp/harinath_bot.urdf
check_urdf /tmp/harinath_bot.urdf
python3 src/harinath_bot_description/scripts/check_geometry.py /tmp/harinath_bot.urdf \
        src/harinath_bot_description/meshes

ros2 launch harinath_bot_description display.launch.py          # RViz + joint sliders
ros2 run tf2_ros tf2_echo base_link left_wheel

ros2 launch harinath_bot_description gazebo.launch.py           # Gazebo + RViz
timeout 25 ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist \
        '{linear: {x: 0.15}, angular: {z: 0.4}}'
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
ros2 topic echo --once /odom --field pose.pose
ros2 run tf2_tools view_frames
```

## 9. Source Code Explanation

![Mesh integration](../Screenshots/05_mesh_integration.png)

*Screenshot 05 – package contents, MD5 of the package meshes (identical to the Fusion exports), all mesh references in the Xacro, and the installed `share/.../meshes` found through `ros2 pkg prefix`.*

![Xacro header](../Screenshots/06_urdf_xacro_header.png)

*Screenshot 06 – Xacro header: CAD-to-ROS frame notes, `package://` mesh path, 0.001 scale, dimensions measured from the STLs and the CAD position of `base_link`.*

![Xacro wheels and caster](../Screenshots/07_urdf_xacro_wheels_caster.png)

*Screenshot 07 – the `drive_wheel` macro (continuous joint about Y, Gazebo friction), its two instantiations with the left/right mesh mapping, and the caster link.*

| File | Content |
|---|---|
| `urdf/harinath_bot.urdf.xacro` | Properties from the STLs; inertia macros (box, cylinder about Y/Z, sphere); materials; links and joints listed in Section 6.3; Gazebo materials and friction; includes the Gazebo plugin file when `use_gazebo_plugins:=true` |
| `urdf/harinath_bot.gazebo.xacro` | `libgazebo_ros_diff_drive.so` and `libgazebo_ros_joint_state_publisher.so` |
| `launch/display.launch.py` | `robot_state_publisher` (Xacro processed with `use_gazebo_plugins:=false`), `joint_state_publisher_gui`, RViz |
| `launch/gazebo.launch.py` | Gazebo environment fixes, `gzserver`/`gzclient`, `robot_state_publisher` (sim time), `spawn_entity.py -topic robot_description`, RViz on frame `odom` |
| `rviz/harinath_bot.rviz` / `harinath_bot_gazebo.rviz` | Grid (0.1 m), RobotModel, TF with names; the Gazebo version adds an `/odom` Odometry display |
| `worlds/empty.world` | Ground plane, sun, GUI camera aimed at the spawn point |
| `scripts/check_geometry.py` | Composes joint and visual offsets for every mesh and compares with the CAD bounding box |
| `scripts/render_stl_assembly.py` | Renders the STLs together (screenshot 04) |
| `CMakeLists.txt` / `package.xml` | Installs `urdf meshes launch rviz worlds`; `gazebo_ros` export of the model path |

## 10. Configuration Details

**Visual** – the original STL meshes, scale `0.001 0.001 0.001`; RViz colours: chassis off-white,
tyres black, sensors dark grey; Gazebo materials `Gazebo/White`, `FlatBlack`, `DarkGrey`, `Grey`.

**Collision** – simple primitives (faster and more stable than triangle meshes):

| Link | Collision shape |
|---|---|
| base_link | box 0.302 × 0.330 × 0.170 m at the chassis centre |
| wheels | cylinder r = 0.100 m, length 0.050 m, rotated to the Y axis |
| caster_link | sphere r = 0.040 m |
| lidar_link | cylinder r = 0.050 m, length 0.030 m |
| camera_link | box 0.030 × 0.030 × 0.025 m |

**Inertial** – solid-body formulas evaluated by Xacro from the measured dimensions. The masses are
estimates for a small plastic robot with hobby motors and battery inside the chassis (total 3.82 kg):

| Link | Mass (kg) | Ixx | Iyy | Izz (kg·m²) |
|---|---|---|---|---|
| base_link (box) | 2.50 | 0.0287 | 0.0250 | 0.0417 |
| each wheel (cylinder) | 0.50 | 0.00135 | 0.00250 | 0.00135 |
| caster (sphere) | 0.10 | 6.4e-5 | 6.4e-5 | 6.4e-5 |
| lidar (cylinder) | 0.17 | 1.19e-4 | 1.19e-4 | 2.13e-4 |
| camera (box) | 0.05 | 6.4e-6 | 6.4e-6 | 7.5e-6 |

**Gazebo contact** – wheels μ1 = μ2 = 1.0, kp = 10⁶, kd = 100; caster μ = 0 so the fixed ball
slides like a free-rolling caster.

**Differential drive** – `wheel_separation` 0.380 m and `wheel_diameter` 0.200 m (both from the
STLs), `max_wheel_torque` 20 N·m, `max_wheel_acceleration` 5 rad/s², command topic `/cmd_vel`,
odometry `/odom` in frame `odom` → `base_footprint`, 50 Hz.

## 11. Problems Encountered

| # | Problem |
|---|---|
| P1 | Fusion 360 cannot run inside Ubuntu, so the design could not be opened or re-exported in the VM |
| P2 | STL names do not match their content (`Harinath-ros.stl` is the LiDAR) or ROS conventions (`left_wheel.stl` is on the robot's right) |
| P3 | STL file name `base_link  (1).stl` contains spaces and brackets – unsafe in mesh URIs |
| P4 | Meshes are in millimetres in one assembly frame, not per-part frames |
| P5 | Window management: `wmctrl -r "Gazebo"` matched the terminal titled "A2 - Gazebo" instead of the Gazebo window |
| P6 | Closing the RViz launch terminal during the demo also stopped RViz and the slider GUI |
| P7 | A wait loop using `pgrep -f` matched its own command line and never ended |

## 12. Troubleshooting Performed

* **P1** – used the STL exports (already present and complete) and the preview image embedded in the
  `.f3d` archive (read with Python `zipfile` + `zstd`). No re-export was necessary.
* **P2** – identified every part from its geometry (size, position, volume) instead of its name;
  documented the mapping in the Xacro and in this report.
* **P3** – the package uses renamed copies; the originals and their working copies keep the
  original names.
* **P4** – scale 0.001 and a visual offset of minus the link's CAD position; verified numerically
  by `check_geometry.py` (0.000 mm error for every mesh).
* **P5** – windows are addressed by exact title / window id.
* **P6** – the display launch was restarted (visible in the recording at about 1:00).
* **P7** – the loop was stopped and the odometry read directly.

No mesh-loading or TF errors occurred in RViz or Gazebo: the `package://` URIs resolved on the
first launch, and `robot_state_publisher` reported all link segments.

## 13. Testing Methodology

1. `colcon build` and `check_urdf` must succeed.
2. **Geometry test** – for every mesh, the bounding box after the URDF transforms must equal the CAD
   bounding box shifted by the CAD position of `base_footprint`; wheels and caster must touch z = 0.
3. **RViz test** – model and TF visible; moving the wheel sliders must rotate the wheel frames
   (checked with `tf2_echo`).
4. **Gazebo test** – robot spawns and rests on the ground; constant `/cmd_vel` must produce the
   circle predicted by v/ω; a zero `Twist` must stop it.
5. **TF test** – `view_frames` must show one connected tree from `odom` to all links.

## 14. Actual Test Results

![Build and validation](../Screenshots/08_build_and_urdf_validation.png)

*Screenshot 08 – colcon build, `check_urdf` link tree and the geometry check: every mesh within 0.000 mm of its CAD position, wheels and caster at z = 0, wheel separation 0.380 m.*

| Test | Result |
|---|---|
| colcon build | `harinath_bot_description` finished, 0 errors |
| check_urdf | Parsed; root `base_footprint`, 1 child `base_link` with 5 children |
| Geometry check | **PASS** – all 6 meshes at their CAD positions (error 0.000 mm); wheel and caster lowest points z = 0.0000 m; separation 0.380 m |
| Wheel joint → TF | Slider −0.758 rad → `tf2_echo` pitch −0.758 rad, translation (0, 0.190, 0) |
| Gazebo spawn | `Successfully spawned entity [harinath_bot]`; diff drive: separation 0.380 m, diameter 0.200 m, subscribed `/cmd_vel`, publishing `/odom` |
| Drive test | Final `/odom` (−0.221, 0.071) m vs. circle prediction (−0.207, 0.062) m for the measured heading of 5.70 rad (radius v/ω = 0.375 m); counter-clockwise as expected for +ω; twist ≈ 0 after the stop command |
| TF tree | `odom → base_footprint` (50 Hz) `→ base_link →` camera/caster/lidar (static), left/right wheel (~20 Hz) |
| Recording | H.264 1280×800, 15 fps, 373 s, 12 MB, decodes without errors |

### RViz

![RViz model](../Screenshots/09_rviz_robot_model.png)

*Screenshot 09 – the robot in RViz built from the Fusion STL meshes, with TF frames and the joint sliders.*

![RViz side view](../Screenshots/10_rviz_side_view_caster.png)

*Screenshot 10 – low side view: caster ball under the front, `base_footprint` on the ground, sensors on top, engraved name on the front face.*

![Wheel joint TF](../Screenshots/11_rviz_wheel_joint_tf.png)

*Screenshot 11 – randomised wheel joints; `tf2_echo base_link left_wheel` shows the same −0.758 rad rotation about Y and the 0.190 m offset; the launch terminal lists the link segments loaded by `robot_state_publisher`.*

### Gazebo

![Gazebo spawn](../Screenshots/12_gazebo_robot_spawned.png)

*Screenshot 12 – the robot in Gazebo with the CAD meshes, and the same robot in RViz with TF and odometry.*

![Diff drive test](../Screenshots/13_gazebo_diff_drive_test.png)

*Screenshot 13 – after the drive test: robot back near the start in Gazebo, the circular `/odom` trail in RViz, and the final odometry in the terminal.*

![TF tree](../Screenshots/14_tf_tree_view_frames.png)

*Screenshot 14 – TF tree from `view_frames` while the simulation runs.*

## 15. Final Output

The ROS 2 package `harinath_bot_description` describes the student's own Fusion 360 robot with the
original STL meshes. It displays correctly in RViz, spawns and drives in Gazebo with a differential
drive, and publishes a complete TF tree. The plain URDF generated from the Xacro is saved as
`URDF/harinath_bot.urdf` (with Gazebo plugins) and `URDF/harinath_bot_rviz_only.urdf`.

## 16. Screen Recording Reference

| File | Duration | Content |
|---|---|---|
| `Screen Recordings/Assignment_2_Robot_Model_Visualization.mp4` | 6 min 13 s | RViz launch and model, joint sliders, orbiting views, wheel TF; Gazebo launch and spawn; differential-drive circle test with odometry; TF tree generation |

![Recording frames](../Screenshots/15_recording_frame_check.png)

*Screenshot 15 – frames extracted from the recording at 30 s, 210 s and 330 s.*

## 17. Evidence Index

| File | Captured | Stage | Proves |
|---|---|---|---|
| 01_cad_directory_contents.png | 23:12:41 | CAD inspection | CAD files found and preserved |
| 02_cad_model_f3d_preview.png | 23:12:55 | CAD inspection | The existing Fusion design |
| 03_stl_mesh_analysis.png | 23:13:15 | CAD inspection | Units, positions, part identities |
| 04_stl_files_assembled_render.png | 23:13:26 | STL files | STLs form the complete robot |
| 05_mesh_integration.png | 23:13:57 | Mesh integration | Meshes in package, paths resolve |
| 06_urdf_xacro_header.png | 23:14:12 | URDF/Xacro | Description and CAD dimensions |
| 07_urdf_xacro_wheels_caster.png | 23:14:30 | URDF/Xacro | Joints, collision, friction |
| 08_build_and_urdf_validation.png | 23:14:50 | Build | Build, URDF valid, geometry correct |
| 09_rviz_robot_model.png | 23:15:36 | RViz | Model displays in RViz |
| 10_rviz_side_view_caster.png | 23:16:07 | RViz | Caster and sensor placement |
| 11_rviz_wheel_joint_tf.png | 23:16:52 | RViz | Wheel joints drive TF |
| 12_gazebo_robot_spawned.png | 23:18:44 | Gazebo | Model loads in Gazebo |
| 13_gazebo_diff_drive_test.png | 23:20:47 | Gazebo | Differential drive works |
| 14_tf_tree_view_frames.png | 23:21:35 | TF | Complete TF tree |
| Assignment_2_Robot_Model_Visualization.mp4 | 23:15:28 – 23:21:51 | Demonstration | Full visualisation demo |
| 15_recording_frame_check.png | 23:22:02 | Verification | Recording is playable |

All on 3 November 2026 (IST); machine log: `Logs/evidence_log.csv`.

## 18. Limitations

* Fusion 360 could not be shown running (it does not run on Linux). The CAD evidence is the original
  `.f3d` file, its embedded preview and the STL exports. A screenshot of the design open in Fusion 360
  on Windows can be added to `Screenshots/` if required.
* The "CAD export process" was not repeated: the STL exports already existed (dated 2 November 2026)
  and were complete and correct, so no new export was performed.
* Masses are estimates (no material data in the STL files); inertias follow from them and the
  measured dimensions.
* LiDAR and camera are mounting links only; their sensor plugins are added in Assignment 3.

## 19. Conclusion

The existing Fusion 360 model was integrated into ROS 2 without recreating the robot. Analysing the
STL exports showed that they share one millimetre assembly frame, which allowed every mesh to be
placed with a single offset, verified to 0.000 mm against the CAD. The resulting Xacro description
contains the chassis, two continuous drive-wheel joints, a frictionless caster, LiDAR and camera
mounting links, primitive collision shapes, inertias and a Gazebo differential drive. It was shown
in RViz and Gazebo, the drive was confirmed to move the robot along the predicted path, and the TF
tree is complete – a sound base for the sensors, SLAM and navigation in Assignments 3–5.
