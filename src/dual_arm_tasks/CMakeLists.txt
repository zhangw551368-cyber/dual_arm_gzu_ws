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
)

catkin_package()

catkin_install_python(PROGRAMS
  scripts/red_object_detector.py
  scripts/single_arm_pick_place.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY config launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
