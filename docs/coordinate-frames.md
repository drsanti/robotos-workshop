# Simulator and SDK coordinate frames

The simulator uses a right-handed **Y-up** world: floor **XZ**, height **+Y**.
Core poses and the Three.js viewport share this frame. Yaw is about +Y;
zero faces +X and positive yaw turns toward -Z.

The warehouse topic contract remains ROS-compatible. All SDKs (Rust, C,
C++, Python, TypeScript, and web) carry the same protobuf fields unchanged;
the middleware does not infer or rotate coordinate frames.

| Quantity | Simulator / layout | Warehouse topics |
|----------|--------------------|------------------|
| Floor position | `x_m`, `z_m` | `pose.position.x = x_m`, `pose.position.y = -z_m` |
| Height | +Y | +Z; warehouse odom reports zero height |
| Yaw | About +Y | Quaternion about +Z, same yaw angle |
| Forward command | `linear_mps` | `Twist.linear.x` (m/s) |
| Turn command | `angular_rps` | `Twist.angular.z` (rad/s) |
| Laser beams | Right / front / left | `ranges[0]` / `[1]` / `[2]` |

For example, simulator `(x_m=4.25, z_m=-3)` becomes odom
`(x=4.25, y=3, z=0)`. Positive yaw is a left turn in both views.
The inverse floor mapping is `z_m = -odom.pose.position.y`.
Do not rename message fields to match the viewport or change the planar
quaternion formula to Y-up when reading `/robot/01/odom`.

For full 3D vectors, the corresponding axis rotation is
`(x_ros, y_ros, z_ros) = (x_sim, -z_sim, y_sim)`. This is a frame conversion,
not an instruction to change arbitrary sensor/body frames: use their
documented frame IDs and transforms. The warehouse adapter publishes planar
odom, not general drone or arm odometry.

The simulator decision is recorded in sibling `robotos-sim` ADR 0006,
`docs/adr/0006-y-up-world-frame.md`. The SDK compatibility decision is
robotos ADR 0028 (`docs/adr/0028-simulator-coordinate-compatibility.md`).

## Packaging

Y-up requires a rebuilt simulator binary with its embedded frontend.
It does not require an ABI or protobuf schema change, or a replacement
firmware archive. A current source checkout alone does not prove a student
bundle is current. Record the source revision, checksums, and checks actually
run in `robotos-workshop/packs/SMOKE.md`; build native apps on their target OS.

## Generic frame APIs: source support and package availability

The source SDKs provide immutable Frame/Convention values, `.directions` with
`.dirs` as an alias, numeric `.axes.X/Y/Z`, explicit startup files and read-only
UUID-addressed frame queries. Host publishers can declare quantity bindings and
strict subscribers can require an exact publisher contract. BasisChange converts
vectors, two-sided xyzw quaternions and 3x3 vector covariance at the same origin.

Canonical application access is `world.frame.directions.UP` or
`robot.body.frame.dirs.F`. Applications own these world/body objects; `world_frame`
and `frame` are ordinary variables, not additional built-in objects. There is no
`robot.F`, `robot.axes.F` or `.dir` API. A default convention describes new frame
declarations; it never changes the meaning of existing topic bytes.

These APIs are implemented in source and a local Windows development wheel was
tested. Earlier student packs do not include the new feature. Check the pack's
verification record before running examples; do not infer availability from docs.
Physical TF/time lookup, pose/Euler covariance, recording frame snapshots, browser
connected discovery and gateway adoption remain pending. Firmware body/sensor axes
are unchanged. See the [frame specification](specs/coordinate-frames.md).

## Optional future-pack profiles (source 2026-11-16)

The maintainer simulator source can add explicit Y-up odometry/command topics
using a startup coordinate file. Existing lessons still use /robot/01/odom,
cmd_vel and scan with ROS-style XY/Z-yaw; do not change their math to angular.y.
Earlier student packs do not contain the new feature. Before teaching an alternate
profile, rebuild/test the native SDK and simulator together, then follow the
[shared frame specification](specs/coordinate-frames.md). New SDK frame metadata
and BasisChange helpers do not perform physical TF or silently convert messages.

Optional source-SDK exercise: [explicit frame lab](coordinate-frame-lab.md).
