cmake_minimum_required(VERSION 3.0.2)
project(dual_arm_tasks)

find_package(catkin REQUIRED COMPONENTS
  cv_bridge
  geometry_msgs
  moveit_commander
  moveit_msgs
  rospy
  robotiq_2f_gripper_control
  sensor_msgs
  tf2_geometry_msgs
  tf2_ros
  visualization_msgs
)

catkin_package()

catkin_install_python(PROGRAMS
  scripts/red_object_detector.py
  scripts/transform_red_object.py
  scripts/publish_camera_link_tf.py
  scripts/red_object_marker.py
  scripts/robotiq_2f_joint_state_visualizer.py
  scripts/activate_right_gripper.py
  scripts/right_arm_visual_pick.py
  scripts/right_arm_pick_readiness.py
  scripts/single_arm_pick_place.py
  scripts/static_joint_state_publisher.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY config launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
