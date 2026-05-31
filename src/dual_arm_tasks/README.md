# Dual Arm Tasks

Start with a guarded left-arm pick-and-place cycle. The default configuration only plans trajectories.

```bash
source /home/gzu/gzu_ws/devel/setup.bash
rosrun dual_arm_tasks single_arm_pick_place.py \
  --config /home/gzu/gzu_ws/src/dual_arm_tasks/config/left_arm_pick_place.yaml
```

Inspect every pose in RViz. Measure the real pick and place coordinates, update the YAML file, and set
`enabled: true` only after the plan-only run succeeds. Real execution requires an additional flag and a
typed confirmation:

```bash
rosrun dual_arm_tasks single_arm_pick_place.py \
  --config /home/gzu/gzu_ws/src/dual_arm_tasks/config/left_arm_pick_place.yaml \
  --execute
```
