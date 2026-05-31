#!/usr/bin/env python3

import argparse
import sys
import time

import moveit_commander
import rospy
import tf.transformations
import yaml
from geometry_msgs.msg import Pose
from moveit_msgs.msg import DisplayTrajectory
from robotiq_2f_gripper_control.msg import Robotiq2FGripper_robot_output


def parse_args():
    parser = argparse.ArgumentParser(description="Plan or execute one guarded pick-and-place cycle.")
    parser.add_argument("--config", required=True, help="Task YAML file.")
    parser.add_argument("--execute", action="store_true", help="Allow commands to reach the real robot.")
    parser.add_argument("--yes", action="store_true", help="Skip the final typed confirmation.")
    return parser.parse_args(rospy.myargv(argv=sys.argv)[1:])


def make_gripper_command(position, activate=True):
    command = Robotiq2FGripper_robot_output()
    command.rACT = 1 if activate else 0
    command.rGTO = 1 if activate else 0
    command.rATR = 0
    command.rPR = position
    command.rSP = 80
    command.rFR = 80
    return command


class SingleArmPickPlace:
    def __init__(self, config, execute):
        self.config = config
        self.execute = execute
        self.arm = moveit_commander.MoveGroupCommander(config["arm_group"])
        self.arm.set_max_velocity_scaling_factor(config["velocity_scaling"])
        self.arm.set_max_acceleration_scaling_factor(config["acceleration_scaling"])
        self.arm.set_planning_time(config["planning_time"])
        self.gripper = rospy.Publisher(
            config["gripper_topic"], Robotiq2FGripper_robot_output, queue_size=1
        )
        self.display = rospy.Publisher(
            "/move_group/display_planned_path", DisplayTrajectory, queue_size=1
        )
        q = tf.transformations.quaternion_from_euler(*config["orientation_rpy"])
        self.orientation = q

    def pose(self, xyz):
        pose = Pose()
        pose.position.x, pose.position.y, pose.position.z = xyz
        pose.orientation.x, pose.orientation.y, pose.orientation.z, pose.orientation.w = self.orientation
        return pose

    def move(self, name):
        target = self.pose(self.config["poses"][name])
        self.arm.set_pose_target(target)
        plan = self.arm.plan()
        trajectory = plan[1] if isinstance(plan, tuple) else plan
        points = trajectory.joint_trajectory.points
        if not points:
            self.arm.clear_pose_targets()
            raise RuntimeError("No valid MoveIt plan for pose: {}".format(name))
        rospy.loginfo("Planned %-10s with %d trajectory points", name, len(points))
        display = DisplayTrajectory()
        display.trajectory_start = self.arm.get_current_state()
        display.trajectory.append(trajectory)
        self.display.publish(display)
        time.sleep(0.8)
        if self.execute:
            if not self.arm.execute(trajectory, wait=True):
                self.arm.clear_pose_targets()
                raise RuntimeError("Execution failed at pose: {}".format(name))
            self.arm.stop()
        self.arm.clear_pose_targets()

    def publish_gripper(self, position, label):
        rospy.loginfo("Gripper command: %s", label)
        if self.execute:
            deadline = time.time() + 5.0
            while self.gripper.get_num_connections() == 0 and time.time() < deadline:
                time.sleep(0.1)
            if self.gripper.get_num_connections() == 0:
                raise RuntimeError("No subscriber connected to gripper topic: {}".format(
                    self.config["gripper_topic"]
                ))
            self.gripper.publish(make_gripper_command(position))
            time.sleep(self.config["gripper_settle_seconds"])

    def run(self):
        self.publish_gripper(0, "open")
        for pose_name in ("home", "pre_grasp", "grasp"):
            self.move(pose_name)
        self.publish_gripper(255, "close")
        for pose_name in ("lift", "pre_place", "place"):
            self.move(pose_name)
        self.publish_gripper(0, "open")
        for pose_name in ("retreat", "home"):
            self.move(pose_name)


def load_config(path):
    with open(path, "r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    required_poses = {"home", "pre_grasp", "grasp", "lift", "pre_place", "place", "retreat"}
    missing = required_poses - set(config.get("poses", {}))
    if missing:
        raise ValueError("Missing poses: {}".format(", ".join(sorted(missing))))
    return config


def main():
    args = parse_args()
    config = load_config(args.config)
    if args.execute and not config.get("enabled", False):
        raise RuntimeError("Real execution is locked. Calibrate poses, then set enabled: true in the YAML file.")

    moveit_commander.roscpp_initialize(sys.argv)
    rospy.init_node("single_arm_pick_place")

    if args.execute and not args.yes:
        answer = input("Workspace clear, E-stop reachable, and RViz plans checked? Type EXECUTE: ")
        if answer != "EXECUTE":
            rospy.logwarn("Cancelled.")
            return

    rospy.loginfo("Mode: %s", "REAL EXECUTION" if args.execute else "PLAN ONLY")
    SingleArmPickPlace(config, args.execute).run()
    rospy.loginfo("Pick-and-place cycle complete.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        rospy.logerr("%s", exc)
        sys.exit(1)
